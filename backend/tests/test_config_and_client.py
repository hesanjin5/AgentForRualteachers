import pytest
from unittest.mock import AsyncMock, patch
from app.config import Settings


class TestSettings:
    def test_default_values(self):
        with patch.dict("os.environ", {}, clear=True):
            settings = Settings(
                OPENAI_API_KEY="",
                OPENAI_API_BASE="https://api.openai.com/v1",
                _env_file=None
            )
            assert settings.APP_NAME == "乡村教师AI Agent"
            assert settings.DEBUG is False
            assert settings.LLM_MODEL == "gpt-4"
            assert settings.MULTIMODAL_MODEL == "gpt-4-vision-preview"
            assert settings.QDRANT_HOST == "localhost"
            assert settings.QDRANT_PORT == 6333
            assert settings.EMBEDDING_MODEL == "qwen3.5"

    def test_custom_values(self):
        settings = Settings(
            APP_NAME="测试应用",
            DEBUG=True,
            OPENAI_API_KEY="test-key",
            _env_file=None
        )
        assert settings.APP_NAME == "测试应用"
        assert settings.DEBUG is True
        assert settings.OPENAI_API_KEY == "test-key"


class TestLLMClientManager:
    def test_get_default_client(self):
        from app.llm_client import LLMClientManager
        LLMClientManager._default_client = None
        client = LLMClientManager.get_default_client()
        assert client is not None
        LLMClientManager._default_client = None

    def test_get_multimodal_client(self):
        from app.llm_client import LLMClientManager
        LLMClientManager._multimodal_client = None
        client = LLMClientManager.get_multimodal_client()
        assert client is not None
        LLMClientManager._multimodal_client = None

    def test_get_minimax_client(self):
        from app.llm_client import LLMClientManager
        LLMClientManager._minimax_client = None
        client = LLMClientManager.get_minimax_client()
        assert client is not None
        LLMClientManager._minimax_client = None

    def test_client_caching(self):
        from app.llm_client import LLMClientManager
        LLMClientManager._default_client = None
        client1 = LLMClientManager.get_default_client()
        client2 = LLMClientManager.get_default_client()
        assert client1 is client2
        LLMClientManager._default_client = None

    @pytest.mark.asyncio
    async def test_close_all(self):
        from app.llm_client import LLMClientManager
        LLMClientManager._default_client = None
        LLMClientManager._multimodal_client = None
        LLMClientManager._minimax_client = None
        LLMClientManager.get_default_client()
        LLMClientManager.get_multimodal_client()
        LLMClientManager.get_minimax_client()
        
        with patch.object(LLMClientManager._default_client, 'close', new_callable=AsyncMock), \
             patch.object(LLMClientManager._multimodal_client, 'close', new_callable=AsyncMock), \
             patch.object(LLMClientManager._minimax_client, 'close', new_callable=AsyncMock):
            await LLMClientManager.close_all()
            assert LLMClientManager._default_client is None
            assert LLMClientManager._multimodal_client is None
            assert LLMClientManager._minimax_client is None
