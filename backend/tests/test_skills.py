import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.skills.base import BaseSkill
from app.skills.registry import SkillRegistry
from app.skills.study_analysis import StudyAnalysisSkill
from app.skills.lesson_plan import LessonPlanSkill


class TestBaseSkill:
    def test_base_skill_schema(self):
        class MockSkill(BaseSkill):
            name = "mock_skill"
            description = "A mock skill"
            async def execute(self, **kwargs):
                return {}
        
        skill = MockSkill()
        schema = skill.get_schema()
        assert schema["name"] == "mock_skill"
        assert schema["description"] == "A mock skill"

    def test_base_skill_abstract(self):
        with pytest.raises(TypeError):
            BaseSkill()


class TestStudyAnalysisSkill:
    @pytest.mark.asyncio
    async def test_analyze_student_not_found(self):
        skill = StudyAnalysisSkill()
        with patch("app.skills.study_analysis.async_session") as mock_session_cls:
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_result = MagicMock()
            mock_result.scalar_one_or_none.return_value = None
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            result = await skill.execute(student_id=999)
            assert "error" in result

    @pytest.mark.asyncio
    async def test_analyze_student_found(self):
        skill = StudyAnalysisSkill()
        with patch("app.skills.study_analysis.async_session") as mock_session_cls:
            mock_student = MagicMock()
            mock_student.name = "张三"
            
            mock_exam = MagicMock()
            mock_exam.obtained_score = 80
            mock_exam.total_score = 100
            
            mock_kp = MagicMock()
            mock_kp.topic = "分数"
            mock_kp.mastery_level = 0.3
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            
            call_count = 0
            async def mock_execute(stmt):
                nonlocal call_count
                call_count += 1
                result = MagicMock()
                if call_count == 1:
                    result.scalar_one_or_none.return_value = mock_student
                elif call_count == 2:
                    result.scalars.return_value.all.return_value = [mock_exam]
                else:
                    result.scalars.return_value.all.return_value = [mock_kp]
                return result
            
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            result = await skill.execute(student_id=1)
            assert "student" in result
            assert result["student"] == "张三"


class TestLessonPlanSkill:
    @pytest.mark.asyncio
    async def test_execute(self):
        with patch("app.skills.lesson_plan.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = '{"lesson_plan": {}, "ppt_outline": {}}'
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            mock_mgr.get_default_client.return_value = mock_client
            
            skill = LessonPlanSkill()
            result = await skill.execute(subject="数学", grade="三年级", topic="分数", objectives="理解分数概念")
            assert "lesson_plan" in result


class TestSkillRegistry:
    def test_register_and_get(self):
        registry = SkillRegistry()
        skill = StudyAnalysisSkill()
        registry.register(skill)
        assert registry.get("study_analysis") is not None

    def test_get_nonexistent(self):
        registry = SkillRegistry()
        assert registry.get("nonexistent") is None

    def test_list_skills(self):
        registry = SkillRegistry()
        skill = StudyAnalysisSkill()
        registry.register(skill)
        skills = registry.list_skills()
        assert len(skills) >= 1

    @pytest.mark.asyncio
    async def test_execute_nonexistent(self):
        registry = SkillRegistry()
        with pytest.raises(ValueError, match="Skill not found"):
            await registry.execute("nonexistent")
