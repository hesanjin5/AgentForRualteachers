import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.agent.state import AgentState
from app.agent.graph import AgentWorkflow


class TestAgentState:
    def test_default_values(self):
        state = AgentState()
        assert state.messages == []
        assert state.context == {}
        assert state.current_student_id is None
        assert state.memory == {}
        assert state.retrieved_docs == []
        assert state.tool_calls == []
        assert state.response == ""
        assert state.needs_reflection is False

    def test_custom_values(self):
        state = AgentState(
            messages=[{"role": "user", "content": "hello"}],
            context={"query": "hello"},
            current_student_id=1,
            response="hi"
        )
        assert len(state.messages) == 1
        assert state.context["query"] == "hello"
        assert state.current_student_id == 1
        assert state.response == "hi"


class TestAgentWorkflow:
    def test_should_retrieve_tool(self, mock_llm_client):
        workflow = AgentWorkflow()
        state = AgentState(context={"query": "搜索数学教材"})
        result = workflow.should_retrieve(state)
        assert result == "tool"

    def test_should_retrieve_rag(self, mock_llm_client):
        workflow = AgentWorkflow()
        state = AgentState(context={"query": "教材上怎么讲分数的"})
        result = workflow.should_retrieve(state)
        assert result == "retrieve"

    def test_should_retrieve_generate(self, mock_llm_client):
        workflow = AgentWorkflow()
        state = AgentState(context={"query": "你好"})
        result = workflow.should_retrieve(state)
        assert result == "generate"

    @pytest.mark.asyncio
    async def test_inject_memory(self, mock_llm_client):
        with patch("app.agent.graph.memory_injector") as mock_injector:
            mock_injector.inject_initial = AsyncMock(return_value={"teacher_work_memory": {}})
            workflow = AgentWorkflow()
            state = AgentState()
            result = await workflow.inject_memory(state)
            assert "memory" in result

    @pytest.mark.asyncio
    async def test_analyze_query(self, mock_llm_client):
        workflow = AgentWorkflow()
        state = AgentState(messages=[{"role": "user", "content": "测试问题"}])
        result = await workflow.analyze_query(state)
        assert result["context"]["query"] == "测试问题"
