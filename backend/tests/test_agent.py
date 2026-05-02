import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.agent.graph import (
    should_retrieve, inject_memory, analyze_query,
    retrieve_docs, generate_response, AgentWorkflow
)


class TestShouldRetrieve:
    def test_tool_keywords(self):
        assert should_retrieve({"context": {"query": "搜索数学教材"}}) == "tool"
        assert should_retrieve({"context": {"query": "在网上查找资料"}}) == "tool"

    def test_retrieve_keywords(self):
        assert should_retrieve({"context": {"query": "教材上怎么讲分数的"}}) == "retrieve"
        assert should_retrieve({"context": {"query": "根据知识点来分析"}}) == "retrieve"

    def test_generate_default(self):
        assert should_retrieve({"context": {"query": "你好"}}) == "generate"
        assert should_retrieve({"context": {"query": "帮我写教案"}}) == "generate"


class TestInjectMemory:
    @pytest.mark.asyncio
    async def test_inject_memory_returns_dict(self):
        result = await inject_memory({"memory": {}})
        assert "memory" in result


class TestAnalyzeQuery:
    @pytest.mark.asyncio
    async def test_extracts_last_message(self):
        result = await analyze_query({"messages": [{"role": "user", "content": "测试问题"}], "context": {}})
        assert result["context"]["query"] == "测试问题"


class TestRetrieveDocs:
    @pytest.mark.asyncio
    async def test_retrieve_returns_docs(self):
        with patch("app.agent.graph.qdrant_manager") as mock_qdrant:
            mock_qdrant.search = AsyncMock(return_value=[{"content": "test", "score": 0.9}])
            result = await retrieve_docs({"context": {"query": "测试"}})
            assert len(result["retrieved_docs"]) == 1

    @pytest.mark.asyncio
    async def test_retrieve_handles_error(self):
        with patch("app.agent.graph.qdrant_manager") as mock_qdrant:
            mock_qdrant.search = AsyncMock(side_effect=Exception("connection error"))
            result = await retrieve_docs({"context": {"query": "测试"}})
            assert result["retrieved_docs"] == []


class TestGenerateResponse:
    @pytest.mark.asyncio
    async def test_generate_calls_llm(self):
        with patch("app.agent.graph._call_llm", return_value="AI回答"):
            result = await generate_response({"messages": [{"role": "user", "content": "你好"}], "memory": {}, "retrieved_docs": []})
            assert result["response"] == "AI回答"

    @pytest.mark.asyncio
    async def test_generate_handles_llm_error(self):
        with patch("app.agent.graph._call_llm", side_effect=Exception("API error")):
            result = await generate_response({"messages": [{"role": "user", "content": "你好"}], "memory": {}, "retrieved_docs": []})
            assert "不可用" in result["response"]


class TestAgentWorkflow:
    def test_compile(self):
        workflow = AgentWorkflow()
        graph = workflow.compile()
        assert graph is not None
