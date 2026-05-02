import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.agent.state import StudentAgentState
from app.agent.graph import StudentAgentWorkflow


class TestStudentAgentState:
    def test_default_values(self):
        state = StudentAgentState()
        assert state.messages == []
        assert state.context == {}
        assert state.student_id is None
        assert state.memory == {}
        assert state.weak_points == []
        assert state.retrieved_docs == []
        assert state.tool_calls == []
        assert state.response == ""
        assert state.needs_reflection is False
        assert state.profile_updated is False

    def test_custom_values(self):
        state = StudentAgentState(
            messages=[{"role": "user", "content": "hello"}],
            student_id=1,
            memory={"learning_style": "visual"},
            weak_points=[{"topic": "分数", "mastery_level": 0.3}]
        )
        assert len(state.messages) == 1
        assert state.student_id == 1
        assert state.memory["learning_style"] == "visual"
        assert len(state.weak_points) == 1


class TestStudentAgentWorkflow:
    def _make_mock_llm(self):
        mock_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "测试回复"
        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        return mock_client

    def test_route_intent_update_profile(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "我喜欢看视频学习"})
        result = workflow.route_intent(state)
        assert result == "update_profile"

    def test_route_intent_update_profile_target(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "把我的数学目标改成85分"})
        result = workflow.route_intent(state)
        assert result == "update_profile"

    def test_route_intent_weak_points(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "我想复习我的薄弱知识点"})
        result = workflow.route_intent(state)
        assert result == "weak_points"

    def test_route_intent_weak_points_practice(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "帮我练习一下不会的题"})
        result = workflow.route_intent(state)
        assert result == "weak_points"

    def test_route_intent_rag(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "什么是分数？"})
        result = workflow.route_intent(state)
        assert result == "rag"

    def test_route_intent_rag_textbook(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "教材上怎么讲分数的加减法"})
        result = workflow.route_intent(state)
        assert result == "rag"

    def test_route_intent_generate(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(context={"query": "你好"})
        result = workflow.route_intent(state)
        assert result == "generate"

    @pytest.mark.asyncio
    async def test_inject_memory(self):
        with patch("app.agent.graph.student_learning_memory") as mock_mem:
            mock_mem.get_full_memory = AsyncMock(return_value={
                "learning_style": "visual",
                "weak_points": [{"topic": "分数", "mastery_level": 0.3, "subject": "数学"}]
            })
            workflow = StudentAgentWorkflow()
            state = StudentAgentState(student_id=1)
            result = await workflow.inject_memory(state)
            assert "memory" in result
            assert "weak_points" in result

    @pytest.mark.asyncio
    async def test_analyze_intent(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(messages=[{"role": "user", "content": "测试问题"}])
        result = await workflow.analyze_intent(state)
        assert result["context"]["query"] == "测试问题"

    @pytest.mark.asyncio
    async def test_rag_retrieve(self):
        with patch("app.agent.graph.self_rag") as mock_rag:
            mock_rag.retrieve = AsyncMock(return_value=[
                {"content": "检索结果", "metadata": {}, "score": 0.9}
            ])
            workflow = StudentAgentWorkflow()
            state = StudentAgentState(context={"query": "什么是分数"})
            result = await workflow.rag_retrieve(state)
            assert "retrieved_docs" in result

    @pytest.mark.asyncio
    async def test_query_weak_points(self):
        with patch("app.agent.graph.llm_client_manager") as mock_mgr:
            mock_mgr.get_default_client.return_value = self._make_mock_llm()
            workflow = StudentAgentWorkflow()
            state = StudentAgentState(
                weak_points=[{"topic": "分数加减法", "mastery_level": 0.3, "subject": "数学"}]
            )
            result = await workflow.query_weak_points(state)
            assert "retrieved_docs" in result

    @pytest.mark.asyncio
    async def test_query_weak_points_empty(self):
        workflow = StudentAgentWorkflow()
        state = StudentAgentState(weak_points=[])
        result = await workflow.query_weak_points(state)
        assert result["retrieved_docs"] == []

    @pytest.mark.asyncio
    async def test_generate_response(self):
        with patch("app.agent.graph.llm_client_manager") as mock_mgr:
            mock_mgr.get_default_client.return_value = self._make_mock_llm()
            workflow = StudentAgentWorkflow()
            state = StudentAgentState(
                messages=[{"role": "user", "content": "你好"}],
                context={"query": "你好"},
                memory={"learning_style": "visual"},
                weak_points=[],
                retrieved_docs=[]
            )
            result = await workflow.generate_response(state)
            assert "response" in result
            assert isinstance(result["response"], str)
