import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.agent.graph import (
    route_intent, inject_memory, analyze_intent,
    rag_retrieve, query_weak_points, generate_response,
    StudentAgentWorkflow
)


class TestRouteIntent:
    def test_update_profile(self):
        assert route_intent({"context": {"query": "我喜欢听觉学习"}}) == "update_profile"
        assert route_intent({"context": {"query": "把偏好改成视觉型"}}) == "update_profile"

    def test_weak_points(self):
        assert route_intent({"context": {"query": "我的薄弱点是什么"}}) == "weak_points"
        assert route_intent({"context": {"query": "帮我练习数学"}}) == "weak_points"

    def test_rag(self):
        assert route_intent({"context": {"query": "什么是分数"}}) == "rag"
        assert route_intent({"context": {"query": "教材上怎么讲"}}) == "rag"

    def test_generate(self):
        assert route_intent({"context": {"query": "你好"}}) == "generate"
        assert route_intent({"context": {"query": "谢谢"}}) == "generate"


class TestInjectMemory:
    @pytest.mark.asyncio
    async def test_inject_memory(self):
        with patch("app.agent.graph.student_learning_memory") as mock_mem:
            mock_mem.get_full_memory = AsyncMock(return_value={"learning_style": "视觉型", "weak_points": []})
            result = await inject_memory({"student_id": 1, "memory": {}, "weak_points": []})
            assert "memory" in result

    @pytest.mark.asyncio
    async def test_inject_memory_error(self):
        with patch("app.agent.graph.student_learning_memory") as mock_mem:
            mock_mem.get_full_memory = AsyncMock(side_effect=Exception("db error"))
            result = await inject_memory({"student_id": 1, "memory": {}, "weak_points": []})
            assert result["memory"] == {}


class TestAnalyzeIntent:
    @pytest.mark.asyncio
    async def test_extracts_query(self):
        result = await analyze_intent({"messages": [{"role": "user", "content": "测试"}], "context": {}})
        assert result["context"]["query"] == "测试"


class TestRagRetrieve:
    @pytest.mark.asyncio
    async def test_retrieve_success(self):
        with patch("app.agent.graph.qdrant_manager") as mock_qdrant:
            mock_qdrant.search = AsyncMock(return_value=[{"content": "test", "score": 0.9}])
            result = await rag_retrieve({"context": {"query": "测试"}})
            assert len(result["retrieved_docs"]) == 1

    @pytest.mark.asyncio
    async def test_retrieve_error(self):
        with patch("app.agent.graph.qdrant_manager") as mock_qdrant:
            mock_qdrant.search = AsyncMock(side_effect=Exception("error"))
            result = await rag_retrieve({"context": {"query": "测试"}})
            assert result["retrieved_docs"] == []


class TestQueryWeakPoints:
    @pytest.mark.asyncio
    async def test_with_weak_points(self):
        with patch("app.agent.graph._call_llm", return_value="加强练习"):
            result = await query_weak_points({"weak_points": [{"topic": "分数运算"}]})
            assert len(result["retrieved_docs"]) == 1

    @pytest.mark.asyncio
    async def test_no_weak_points(self):
        result = await query_weak_points({"weak_points": []})
        assert result["retrieved_docs"] == []


class TestGenerateResponse:
    @pytest.mark.asyncio
    async def test_generate_success(self):
        with patch("app.agent.graph._call_llm", return_value="你好！"):
            result = await generate_response({"messages": [{"role": "user", "content": "你好"}], "memory": {}, "weak_points": [], "retrieved_docs": []})
            assert result["response"] == "你好！"

    @pytest.mark.asyncio
    async def test_generate_error(self):
        with patch("app.agent.graph._call_llm", side_effect=Exception("API error")):
            result = await generate_response({"messages": [{"role": "user", "content": "你好"}], "memory": {}, "weak_points": [], "retrieved_docs": []})
            assert "不可用" in result["response"]


class TestStudentAgentWorkflow:
    def test_compile(self):
        workflow = StudentAgentWorkflow()
        assert workflow.graph is not None
