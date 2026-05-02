import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.rag.self_rag import SelfRAG
from app.rag.qdrant_client import QdrantManager


class TestSelfRAG:
    @pytest.mark.asyncio
    async def test_retrieve(self, mock_embedding, mock_qdrant):
        with patch("app.rag.self_rag.qdrant_manager", mock_qdrant):
            rag = SelfRAG()
            result = await rag.retrieve("测试查询")
            assert isinstance(result, list)
            assert len(result) > 0

    @pytest.mark.asyncio
    async def test_generate(self):
        with patch("app.rag.self_rag.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "生成的回答"
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            mock_mgr.get_default_client.return_value = mock_client
            
            rag = SelfRAG()
            result = await rag.generate("测试问题", "测试上下文")
            assert isinstance(result, str)

    @pytest.mark.asyncio
    async def test_reflect(self):
        with patch("app.rag.self_rag.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = '{"is_supported": true}'
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            mock_mgr.get_default_client.return_value = mock_client
            
            rag = SelfRAG()
            result = await rag.reflect("测试问题", "测试回答", "测试上下文")
            assert "reflection" in result

    @pytest.mark.asyncio
    async def test_execute(self, mock_embedding, mock_qdrant):
        with patch("app.rag.self_rag.qdrant_manager", mock_qdrant), \
             patch("app.rag.self_rag.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "最终回答"
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            mock_mgr.get_default_client.return_value = mock_client
            
            rag = SelfRAG()
            result = await rag.execute("测试查询")
            assert "response" in result
            assert "contexts" in result


class TestQdrantManager:
    @pytest.mark.asyncio
    async def test_add_documents(self):
        with patch("app.rag.qdrant_client.QdrantClient") as mock_cls:
            mock_client = MagicMock()
            mock_client.get_collections.return_value = MagicMock(collections=[])
            mock_client.upsert = MagicMock()
            mock_cls.return_value = mock_client
            
            manager = QdrantManager()
            docs = [
                {"vector": [0.1] * 768, "content": "测试文档", "metadata": {}, "level": "paragraph", "doc_id": "test1"}
            ]
            result = await manager.add_documents(docs)
            assert result is True

    @pytest.mark.asyncio
    async def test_search(self):
        with patch("app.rag.qdrant_client.QdrantClient") as mock_cls:
            mock_point = MagicMock()
            mock_point.payload = {"content": "测试内容", "metadata": {}, "content_type": "text", "image_path": ""}
            mock_point.score = 0.9
            
            mock_client = MagicMock()
            mock_client.get_collections.return_value = MagicMock(collections=[])
            mock_client.search.return_value = [mock_point]
            mock_cls.return_value = mock_client
            
            manager = QdrantManager()
            result = await manager.search([0.1] * 768, limit=5)
            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0]["content"] == "测试内容"

    @pytest.mark.asyncio
    async def test_search_by_type(self):
        with patch("app.rag.qdrant_client.QdrantClient") as mock_cls:
            mock_point = MagicMock()
            mock_point.payload = {"content": "图片描述", "metadata": {}, "content_type": "image", "image_path": "/test.jpg"}
            mock_point.score = 0.9
            
            mock_client = MagicMock()
            mock_client.get_collections.return_value = MagicMock(collections=[])
            mock_client.search.return_value = [mock_point]
            mock_cls.return_value = mock_client
            
            manager = QdrantManager()
            result = await manager.search_by_type([0.1] * 768, content_type="image", limit=5)
            assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_search_multimodal(self):
        with patch("app.rag.qdrant_client.QdrantClient") as mock_cls:
            mock_text_point = MagicMock()
            mock_text_point.payload = {"content": "文本", "metadata": {}, "content_type": "text", "image_path": ""}
            mock_text_point.score = 0.9
            
            mock_image_point = MagicMock()
            mock_image_point.payload = {"content": "图片", "metadata": {}, "content_type": "image", "image_path": "/img.jpg"}
            mock_image_point.score = 0.8
            
            mock_client = MagicMock()
            mock_client.get_collections.return_value = MagicMock(collections=[])
            mock_client.search.side_effect = [[mock_text_point], [mock_image_point]]
            mock_cls.return_value = mock_client
            
            manager = QdrantManager()
            result = await manager.search_multimodal([0.1] * 768, top_k=5)
            assert "text_results" in result
            assert "image_results" in result
