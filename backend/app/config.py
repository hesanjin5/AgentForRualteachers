"""配置管理"""
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    APP_NAME: str = "乡村教师AI Agent"
    DEBUG: bool = False
    
    OPENAI_API_KEY: str = ""
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4"
    MULTIMODAL_MODEL: str = "gpt-4-vision-preview"
    
    MINIMAX_API_KEY: str = ""
    MINIMAX_API_BASE: str = "https://api.minimax.chat/v1"
    
    TAVILY_API_KEY: str = ""
    JINA_API_KEY: str = ""
    INFOQUEST_API_KEY: str = ""
    
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "teacher_rag"
    
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/teacher.db"
    
    MEMORY_DIR: str = "./data/memory"
    
    EMBEDDING_MODEL: str = "qwen3.5"
    MULTIMODAL_EMBEDDING_MODEL: str = "clip-vit-base-patch32"
    
    CORS_ORIGINS: str = "*"
    
    class Config:
        env_file = ".env"


settings = Settings()
