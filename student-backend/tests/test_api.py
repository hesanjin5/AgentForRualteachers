import pytest
import sys
import os
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture
async def client():
    student_backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    if student_backend_path not in sys.path:
        sys.path.insert(0, student_backend_path)
    
    with patch("app.database.connection.init_db", new_callable=AsyncMock):
        from main import app
        from httpx import AsyncClient, ASGITransport
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health(self, client):
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestAuthAPI:
    @pytest.mark.asyncio
    async def test_login_success(self, client):
        mock_student = MagicMock()
        mock_student.id = 1
        mock_student.name = "张三"
        mock_student.grade = "三年级"
        mock_student.class_name = "1班"
        
        with patch("app.api.routes.auth.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = mock_student
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            response = await client.post("/api/auth/login", json={
                "name": "张三",
                "class_name": "1班"
            })
            assert response.status_code == 200
            data = response.json()
            assert data["student_id"] == 1
            assert data["name"] == "张三"

    @pytest.mark.asyncio
    async def test_login_not_found(self, client):
        with patch("app.api.routes.auth.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            response = await client.post("/api/auth/login", json={
                "name": "不存在",
                "class_name": "1班"
            })
            assert response.status_code == 404


class TestLearningAPI:
    @pytest.mark.asyncio
    async def test_get_weak_points(self, client):
        with patch("app.api.routes.learning.async_session") as mock_session_cls:
            mock_kp = MagicMock()
            mock_kp.topic = "分数加减法"
            mock_kp.mastery_level = 0.3
            mock_kp.subject = "数学"
            mock_kp.notes = ""
            
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = [mock_kp]
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            response = await client.get("/api/learning/weak-points?student_id=1")
            assert response.status_code == 200
            data = response.json()
            assert "weak_points" in data

    @pytest.mark.asyncio
    async def test_get_progress(self, client):
        with patch("app.api.routes.learning.async_session") as mock_session_cls:
            mock_kp = MagicMock()
            mock_kp.mastery_level = 0.9
            
            mock_exam = MagicMock()
            mock_exam.obtained_score = 80
            mock_exam.total_score = 100
            
            call_count = 0
            async def mock_execute(stmt):
                nonlocal call_count
                call_count += 1
                result = MagicMock()
                if call_count == 1:
                    result.scalars.return_value.all.return_value = [mock_kp]
                else:
                    result.scalars.return_value.all.return_value = [mock_exam]
                return result
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            response = await client.get("/api/learning/progress?student_id=1")
            assert response.status_code == 200
            data = response.json()
            assert "mastered" in data
            assert "mastery_rate" in data

    @pytest.mark.asyncio
    async def test_get_wrong_questions(self, client):
        with patch("app.api.routes.learning.async_session") as mock_session_cls:
            mock_exam = MagicMock()
            mock_exam.exam_name = "期中考试"
            mock_exam.subject = "数学"
            mock_exam.wrong_questions = ["1+1=3"]
            mock_exam.exam_date = None
            
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = [mock_exam]
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            response = await client.get("/api/learning/wrong-questions?student_id=1")
            assert response.status_code == 200
            data = response.json()
            assert "wrong_questions" in data


class TestProfileAPI:
    @pytest.mark.asyncio
    async def test_get_profile(self, client):
        with patch("app.api.routes.profile.async_session") as mock_session_cls:
            mock_student = MagicMock()
            mock_student.id = 1
            mock_student.name = "张三"
            mock_student.grade = "三年级"
            mock_student.class_name = "1班"
            mock_student.weak_subjects = []
            
            mock_memory = MagicMock()
            mock_memory.personality_traits = {}
            mock_memory.learning_style = "视觉型"
            mock_memory.preferences = {"question_type": "选择题"}
            mock_memory.progress_history = []
            
            call_count = 0
            async def mock_execute(stmt):
                nonlocal call_count
                call_count += 1
                result = MagicMock()
                if call_count == 1:
                    result.scalar_one_or_none.return_value = mock_student
                else:
                    result.scalar_one_or_none.return_value = mock_memory
                return result
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            response = await client.get("/api/profile/?student_id=1")
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "张三"
            assert data["learning_style"] == "视觉型"

    @pytest.mark.asyncio
    async def test_get_profile_not_found(self, client):
        with patch("app.api.routes.profile.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            response = await client.get("/api/profile/?student_id=999")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_profile(self, client):
        with patch("app.api.routes.profile.async_session") as mock_session_cls:
            mock_memory = MagicMock()
            mock_memory.student_id = 1
            mock_memory.learning_style = "视觉型"
            
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = mock_memory
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session.commit = AsyncMock()
            mock_session_cls.return_value = mock_session
            
            response = await client.put("/api/profile/", json={
                "student_id": 1,
                "learning_style": "听觉型"
            })
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
