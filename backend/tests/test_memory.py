import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.memory.student_memory import StudentMemoryManager
from app.memory.teacher_memory import TeacherMemoryManager
from app.memory.teaching_memory import TeachingMemoryManager
from app.memory.injector import MemoryInjector


class TestStudentMemoryManager:
    @pytest.mark.asyncio
    async def test_get_memory_found(self, db_session):
        from app.database.models import StudentMemory
        memory = StudentMemory(
            student_id=1,
            personality_traits={"type": "active"},
            learning_style="visual",
            preferences={"question_type": "选择题"},
            progress_history=[]
        )
        db_session.add(memory)
        await db_session.commit()
        
        with patch("app.memory.student_memory.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = memory
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            manager = StudentMemoryManager()
            result = await manager.get_memory(student_id=1)
            assert result is not None
            assert result["learning_style"] == "visual"

    @pytest.mark.asyncio
    async def test_get_memory_not_found(self):
        with patch("app.memory.student_memory.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            manager = StudentMemoryManager()
            result = await manager.get_memory(student_id=999)
            assert result is None

    @pytest.mark.asyncio
    async def test_update_memory(self):
        with patch("app.memory.student_memory.async_session") as mock_session_cls:
            mock_memory = MagicMock()
            mock_memory.student_id = 1
            
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = mock_memory
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session.commit = AsyncMock()
            mock_session_cls.return_value = mock_session
            
            manager = StudentMemoryManager()
            result = await manager.update_memory(1, {"learning_style": "auditory"})
            assert result is True


class TestTeacherMemoryManager:
    @pytest.mark.asyncio
    async def test_get_memory(self, tmp_path):
        import json
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        memory_file = memory_dir / "teacher_work.json"
        memory_file.write_text(json.dumps({"tasks": [], "preferences": {}, "current_context": {}}), encoding="utf-8")
        
        with patch("app.memory.teacher_memory.settings") as mock_settings:
            mock_settings.MEMORY_DIR = str(memory_dir)
            manager = TeacherMemoryManager()
            manager.file_path = str(memory_file)
            result = await manager.get_memory()
            assert "tasks" in result
            assert "preferences" in result

    @pytest.mark.asyncio
    async def test_update_memory(self, tmp_path):
        import json
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        memory_file = memory_dir / "teacher_work.json"
        memory_file.write_text(json.dumps({"tasks": [], "preferences": {}, "current_context": {}}), encoding="utf-8")
        
        with patch("app.memory.teacher_memory.settings") as mock_settings:
            mock_settings.MEMORY_DIR = str(memory_dir)
            manager = TeacherMemoryManager()
            manager.file_path = str(memory_file)
            result = await manager.update_memory({"tasks": [{"name": "test"}], "preferences": {}, "current_context": {}})
            assert result is True


class TestTeachingMemoryManager:
    @pytest.mark.asyncio
    async def test_get_memory(self, tmp_path):
        import json
        memory_dir = tmp_path / "memory"
        memory_dir.mkdir()
        memory_file = memory_dir / "teaching.json"
        memory_file.write_text(json.dumps({"experiences": [], "success_cases": [], "resources": []}), encoding="utf-8")
        
        with patch("app.memory.teaching_memory.settings") as mock_settings:
            mock_settings.MEMORY_DIR = str(memory_dir)
            manager = TeachingMemoryManager()
            manager.file_path = str(memory_file)
            result = await manager.get_memory()
            assert "experiences" in result


class TestMemoryInjector:
    @pytest.mark.asyncio
    async def test_inject_initial(self):
        with patch("app.memory.injector.teacher_memory_manager") as mock_teacher:
            mock_teacher.get_memory = AsyncMock(return_value={"tasks": [], "preferences": {}})
            injector = MemoryInjector()
            result = await injector.inject_initial()
            assert "teacher_work_memory" in result

    @pytest.mark.asyncio
    async def test_inject_student_memory(self):
        with patch("app.memory.injector.student_memory_manager") as mock_student:
            mock_student.get_memory = AsyncMock(return_value={"learning_style": "visual"})
            injector = MemoryInjector()
            result = await injector.inject_student_memory(student_id=1)
            assert result is not None
            assert "student_memory" in result

    @pytest.mark.asyncio
    async def test_inject_student_memory_not_found(self):
        with patch("app.memory.injector.student_memory_manager") as mock_student:
            mock_student.get_memory = AsyncMock(return_value=None)
            injector = MemoryInjector()
            result = await injector.inject_student_memory(student_id=999)
            assert result is None

    @pytest.mark.asyncio
    async def test_inject_all(self):
        with patch("app.memory.injector.teacher_memory_manager") as mock_teacher, \
             patch("app.memory.injector.student_memory_manager") as mock_student, \
             patch("app.memory.injector.teaching_memory_manager") as mock_teaching:
            mock_teacher.get_memory = AsyncMock(return_value={"tasks": []})
            mock_student.get_memory = AsyncMock(return_value={"learning_style": "visual"})
            mock_teaching.get_memory = AsyncMock(return_value={"experiences": []})
            
            injector = MemoryInjector()
            result = await injector.inject_all(student_id=1)
            assert "teacher_work" in result
            assert "student" in result
            assert "teaching" in result
