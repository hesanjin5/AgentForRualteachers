import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.skills.weak_point_drill import WeakPointDrillSkill
from app.skills.personalized_plan import PersonalizedPlanSkill
from app.skills.wrong_question_analysis import WrongQuestionAnalysisSkill


def make_mock_llm():
    mock_client = AsyncMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "测试回复内容"
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
    return mock_client


class TestWeakPointDrillSkill:
    def test_skill_properties(self):
        skill = WeakPointDrillSkill()
        assert skill.name == "weak_point_drill"
        assert "薄弱" in skill.description

    @pytest.mark.asyncio
    async def test_execute_no_weak_points(self):
        with patch("app.skills.weak_point_drill.async_session") as mock_session_cls:
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = []
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            skill = WeakPointDrillSkill()
            result = await skill.execute(student_id=1)
            assert "message" in result
            assert "drills" in result
            assert len(result["drills"]) == 0

    @pytest.mark.asyncio
    async def test_execute_with_weak_points(self):
        with patch("app.skills.weak_point_drill.async_session") as mock_session_cls, \
             patch("app.skills.weak_point_drill.llm_client_manager") as mock_mgr:
            mock_mgr.get_default_client.return_value = make_mock_llm()
            
            mock_kp = MagicMock()
            mock_kp.topic = "分数加减法"
            mock_kp.mastery_level = 0.3
            mock_kp.subject = "数学"
            
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = [mock_kp]
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            skill = WeakPointDrillSkill()
            result = await skill.execute(student_id=1)
            assert "weak_points" in result
            assert "drill_content" in result
            assert len(result["weak_points"]) == 1


class TestPersonalizedPlanSkill:
    def test_skill_properties(self):
        skill = PersonalizedPlanSkill()
        assert skill.name == "personalized_plan"
        assert "学习路线" in skill.description

    @pytest.mark.asyncio
    async def test_execute(self):
        with patch("app.skills.personalized_plan.async_session") as mock_session_cls, \
             patch("app.skills.personalized_plan.llm_client_manager") as mock_mgr:
            mock_mgr.get_default_client.return_value = make_mock_llm()
            
            mock_kp = MagicMock()
            mock_kp.topic = "分数"
            mock_kp.mastery_level = 0.5
            mock_kp.subject = "数学"
            
            mock_memory = MagicMock()
            mock_memory.learning_style = "视觉型"
            mock_memory.preferences = {"question_type": "选择题"}
            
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
                elif call_count == 2:
                    result.scalar_one_or_none.return_value = mock_memory
                else:
                    result.scalars.return_value.all.return_value = [mock_exam]
                return result
            
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = mock_execute
            mock_session_cls.return_value = mock_session
            
            skill = PersonalizedPlanSkill()
            result = await skill.execute(student_id=1)
            assert "plan" in result


class TestWrongQuestionAnalysisSkill:
    def test_skill_properties(self):
        skill = WrongQuestionAnalysisSkill()
        assert skill.name == "wrong_question_analysis"
        assert "错题" in skill.description

    @pytest.mark.asyncio
    async def test_execute_no_wrong_questions(self):
        with patch("app.skills.wrong_question_analysis.async_session") as mock_session_cls:
            mock_exam = MagicMock()
            mock_exam.wrong_questions = []
            
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = [mock_exam]
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            skill = WrongQuestionAnalysisSkill()
            result = await skill.execute(student_id=1)
            assert "message" in result
            assert "暂无错题" in result["message"]

    @pytest.mark.asyncio
    async def test_execute_with_wrong_questions(self):
        with patch("app.skills.wrong_question_analysis.async_session") as mock_session_cls, \
             patch("app.skills.wrong_question_analysis.llm_client_manager") as mock_mgr:
            mock_mgr.get_default_client.return_value = make_mock_llm()
            
            mock_exam = MagicMock()
            mock_exam.wrong_questions = ["1+1=3", "2+2=5"]
            mock_exam.exam_name = "期中考试"
            mock_exam.subject = "数学"
            
            mock_result = MagicMock()
            mock_result.scalars.return_value.all.return_value = [mock_exam]
            mock_session = AsyncMock()
            mock_session.__aenter__ = AsyncMock(return_value=mock_session)
            mock_session.__aexit__ = AsyncMock(return_value=False)
            mock_session.execute = AsyncMock(return_value=mock_result)
            mock_session_cls.return_value = mock_session
            
            skill = WrongQuestionAnalysisSkill()
            result = await skill.execute(student_id=1)
            assert "wrong_count" in result
            assert "analysis" in result
            assert result["wrong_count"] == 2
