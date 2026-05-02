from typing import Optional
from openai import AsyncOpenAI
from app.config import settings


class LLMClientManager:
    _default_client: Optional[AsyncOpenAI] = None
    _multimodal_client: Optional[AsyncOpenAI] = None
    _minimax_client: Optional[AsyncOpenAI] = None

    @classmethod
    def get_default_client(cls) -> AsyncOpenAI:
        if cls._default_client is None:
            cls._default_client = AsyncOpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_API_BASE,
                timeout=30.0,
                max_retries=2
            )
        return cls._default_client

    @classmethod
    def get_multimodal_client(cls) -> AsyncOpenAI:
        if cls._multimodal_client is None:
            cls._multimodal_client = AsyncOpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_API_BASE,
                timeout=60.0,
                max_retries=2
            )
        return cls._multimodal_client

    @classmethod
    def get_minimax_client(cls) -> AsyncOpenAI:
        if cls._minimax_client is None:
            cls._minimax_client = AsyncOpenAI(
                api_key=settings.MINIMAX_API_KEY,
                base_url=settings.MINIMAX_API_BASE,
                timeout=30.0,
                max_retries=2
            )
        return cls._minimax_client

    @classmethod
    async def close_all(cls):
        if cls._default_client:
            await cls._default_client.close()
            cls._default_client = None
        if cls._multimodal_client:
            await cls._multimodal_client.close()
            cls._multimodal_client = None
        if cls._minimax_client:
            await cls._minimax_client.close()
            cls._minimax_client = None

    @classmethod
    async def health_check(cls) -> bool:
        try:
            client = cls.get_default_client()
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1
            )
            return True
        except Exception:
            return False


llm_client_manager = LLMClientManager()
