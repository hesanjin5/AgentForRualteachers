import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.memory.student_learning_memory import StudentLearningMemory


class TestStudentLearningMemory:
    @pytest.mark.asyncio
    async def test_get_full_memory(self):
        with patch("app.memory.student_learning_memory.async_session") as mock_session_cls:
            mock_memory = MagicMock()
            mock_memory.learning_style = "视觉型"
            mock_memory.preferences = {"question_type": "选择题"}
            mock_memory.personality_traits = {"type": "active"}
            mock_memory.progress_history = []
            
            mock_kp = MagicMock()
            mock_kp.topic = "分数加减法"
            mock_kp.mastery_level = 0.3
            mock_kp.subject = "数学"
            
            mock_kp2 = MagicMock()
            mock_kp2.topic = "乘法口诀"
            mock_kp2.mastery_level = 0.9
            mock_kp2.subject = "数学"
            
            mock_exam = MagicMock()
            mock_exam.obtained_score = 80
            mock_exam.total_score = 100
            
            call_count = 0
            async def mock_execute(stmt):
                nonlocal call_count
                call_count += 1
                result = MagicMock()
                if call_count == 1:
                    result.scalar_one_or_none.return_value = mock_memory
                elif call_count == 2:
                    result.scalars.return_value.all.return_value = [mock_kp, mock_kp2]
                else:
                    result.scalars.return_value.all.return_value = [mock_exam]
                return result
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            memory = StudentLearningMemory()
            result = await memory.get_full_memory(student_id=1)
            assert result["learning_style"] == "视觉型"
            assert result["preferences"]["question_type"] == "选择题"
            assert len(result["weak_points"]) == 1
            assert result["weak_points"][0]["topic"] == "分数加减法"
            assert result["total_knowledge_points"] == 2
            assert result["average_score"] == 80.0
            assert result["total_exams"] == 1

    @pytest.mark.asyncio
    async def test_get_full_memory_no_data(self):
        with patch("app.memory.student_learning_memory.async_session") as mock_session_cls:
            call_count = 0
            async def mock_execute(stmt):
                nonlocal call_count
                call_count += 1
                result = MagicMock()
                if call_count == 1:
                    result.scalar_one_or_none.return_value = None
                elif call_count == 2:
                    result.scalars.return_value.all.return_value = []
                else:
                    result.scalars.return_value.all.return_value = []
                return result
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            memory = StudentLearningMemory()
            result = await memory.get_full_memory(student_id=999)
            assert result["learning_style"] == ""
            assert result["weak_points"] == []
            assert result["total_knowledge_points"] == 0
            assert result["average_score"] == 0

    @pytest.mark.asyncio
    async def test_update_memory_existing(self):
        with patch("app.memory.student_learning_memory.async_session") as mock_session_cls:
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
            
            memory = StudentLearningMemory()
            result = await memory.update_memory(1, {"learning_style": "听觉型"})
            assert result is True

    @pytest.mark.asyncio
    async def test_update_memory_new(self):
        with patch("app.memory.student_learning_memory.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session.commit = AsyncMock()
            mock_session.add = MagicMock()
            mock_session_cls.return_value = mock_session
            
            memory = StudentLearningMemory()
            result = await memory.update_memory(1, {"learning_style": "视觉型"})
            assert result is True
