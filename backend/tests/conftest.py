import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

TEST_DB_URL = "sqlite+aiosqlite:///./test_teacher.db"

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def db_session():
    from app.database.connection import Base
    engine = create_async_engine(TEST_DB_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    TestSession = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with TestSession() as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()

@pytest.fixture
def mock_llm_response():
    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock()]
    mock_resp.choices[0].message.content = "测试回复内容"
    return mock_resp

@pytest.fixture
def mock_llm_client(mock_llm_response):
    with patch("app.llm_client.llm_client_manager") as mock:
        mock_client = AsyncMock()
        mock_client.chat.completions.create = AsyncMock(return_value=mock_llm_response)
        mock_client.embeddings.create = AsyncMock(return_value=MagicMock(
            data=[MagicMock(embedding=[0.1] * 768)]
        ))
        mock_client.close = AsyncMock()
        mock.get_default_client.return_value = mock_client
        mock.get_multimodal_client.return_value = mock_client
        mock.get_minimax_client.return_value = mock_client
        mock.close_all = AsyncMock()
        mock.health_check = AsyncMock(return_value=True)
        yield mock

@pytest.fixture
def mock_qdrant():
    with patch("app.rag.qdrant_client.qdrant_manager") as mock:
        mock.search = AsyncMock(return_value=[
            {"content": "测试内容1", "metadata": {}, "score": 0.9, "content_type": "text", "image_path": ""},
            {"content": "测试内容2", "metadata": {}, "score": 0.8, "content_type": "text", "image_path": ""}
        ])
        mock.search_hierarchical = AsyncMock(return_value=[
            {"content": "层级测试内容", "metadata": {}, "score": 0.85, "content_type": "text", "image_path": ""}
        ])
        mock.search_by_type = AsyncMock(return_value=[
            {"content": "图片描述", "metadata": {}, "score": 0.9, "content_type": "image", "image_path": "/test.jpg"}
        ])
        mock.search_multimodal = AsyncMock(return_value={
            "text_results": [{"content": "文本结果", "metadata": {}, "score": 0.9, "content_type": "text", "image_path": ""}],
            "image_results": [{"content": "图片结果", "metadata": {}, "score": 0.8, "content_type": "image", "image_path": "/img.jpg"}]
        })
        mock.add_documents = AsyncMock(return_value=True)
        mock.add_multimodal_document = AsyncMock(return_value=True)
        mock.init_collection = AsyncMock()
        yield mock

@pytest.fixture
def mock_embedding():
    with patch("app.rag.embedding.embedding_model") as mock:
        mock.embed = AsyncMock(return_value=[0.1] * 768)
        yield mock

@pytest.fixture
def mock_multimodal_embedding():
    with patch("app.rag.multimodal_embedding.multimodal_embedding_model") as mock:
        mock.embed_text = AsyncMock(return_value=[0.1] * 768)
        mock.embed_image = AsyncMock(return_value=[0.2] * 768)
        mock.embed = AsyncMock(return_value=[0.1] * 768)
        yield mock
