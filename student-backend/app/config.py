"""配置管理"""
import os
from pydantic_settings import BaseSettings
from typing import Optional, List

_backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
_shared_db_path = os.path.join(_backend_dir, 'data', 'teacher.db')

_default_db_url = f"sqlite+aiosqlite:///{_shared_db_path}" if os.path.exists(os.path.dirname(_shared_db_path)) or not os.path.exists("/.dockerenv") else "sqlite+aiosqlite:///./data/teacher.db"
_default_memory_dir = os.path.join(_backend_dir, 'data', 'memory') if not os.path.exists("/.dockerenv") else "./data/memory"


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
    
    DATABASE_URL: str = _default_db_url
    
    MEMORY_DIR: str = _default_memory_dir
    
    EMBEDDING_MODEL: str = "qwen3.5"
    MULTIMODAL_EMBEDDING_MODEL: str = "clip-vit-base-patch32"
    
    CORS_ORIGINS: str = "*"
    
    class Config:
        env_file = ".env"


settings = Settings()
