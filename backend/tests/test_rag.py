import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.rag.qdrant_client import QdrantManager


class TestQdrantManager:
    def test_init(self):
        manager = QdrantManager()
        assert manager.client is None
        assert manager.collection_name == "knowledge_base"

    @pytest.mark.asyncio
    async def test_add_document_no_connection(self):
        manager = QdrantManager()
        with patch.object(manager, '_ensure_collection', return_value=False):
            result = await manager.add_document("test text")
            assert result is False

    @pytest.mark.asyncio
    async def test_search_no_connection(self):
        manager = QdrantManager()
        with patch.object(manager, '_ensure_collection', return_value=False):
            result = await manager.search("test query")
            assert result == []

    @pytest.mark.asyncio
    async def test_add_document_success(self):
        manager = QdrantManager()
        with patch.object(manager, '_ensure_collection', return_value=True), \
             patch.object(manager, '_get_client') as mock_client, \
             patch.object(manager, '_embed_text', return_value=[0.1] * 768):
            mock_qdrant = MagicMock()
            mock_client.return_value = mock_qdrant
            result = await manager.add_document("test text")
            assert result is True

    @pytest.mark.asyncio
    async def test_search_success(self):
        manager = QdrantManager()
        mock_result = MagicMock()
        mock_result.payload = {"content": "found text", "metadata": {}}
        mock_result.score = 0.95
        with patch.object(manager, '_ensure_collection', return_value=True), \
             patch.object(manager, '_get_client') as mock_client, \
             patch.object(manager, '_embed_text', return_value=[0.1] * 768):
            mock_qdrant = MagicMock()
            mock_qdrant.search.return_value = [mock_result]
            mock_client.return_value = mock_qdrant
            result = await manager.search("test query")
            assert len(result) == 1
            assert result[0]["content"] == "found text"

    @pytest.mark.asyncio
    async def test_add_documents_from_file(self):
        manager = QdrantManager()
        with patch.object(manager, 'add_document', new_callable=AsyncMock, return_value=True):
            results = await manager.add_documents_from_file("hello world test", "test.txt")
            assert len(results) >= 1
            assert all(r["success"] for r in results)

    def test_split_text_short(self):
        manager = QdrantManager()
        chunks = manager._split_text("short text", chunk_size=500)
        assert len(chunks) == 1

    def test_split_text_long(self):
        manager = QdrantManager()
        text = "a" * 1200
        chunks = manager._split_text(text, chunk_size=500, overlap=50)
        assert len(chunks) >= 2

    def test_health_check_disconnected(self):
        manager = QdrantManager()
        with patch.object(manager, '_get_client', return_value=None):
            result = manager.health_check()
            assert result["status"] == "disconnected"
