import sys
import os
import types

backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
student_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, backend_path)
sys.path.insert(0, student_path)

backend_app_path = os.path.join(backend_path, 'app')
student_app_path = os.path.join(student_path, 'app')

shared_modules = [
    'app.config',
    'app.llm_client',
    'app.database', 'app.database.connection', 'app.database.models',
    'app.rag', 'app.rag.qdrant_client', 'app.rag.embedding', 'app.rag.self_rag',
    'app.rag.multimodal_embedding', 'app.rag.multimodal_rag',
    'app.memory', 'app.memory.student_memory', 'app.memory.teacher_memory',
    'app.memory.teaching_memory', 'app.memory.injector',
    'app.tools', 'app.tools.base', 'app.tools.registry',
    'app.tools.web_search', 'app.tools.ocr', 'app.tools.image_understanding',
    'app.tools.tavily_search', 'app.tools.jina_reader',
    'app.skills', 'app.skills.base', 'app.skills.registry',
    'app.skills.study_analysis', 'app.skills.lesson_plan',
    'app.agent', 'app.agent.state', 'app.agent.graph',
]

for pkg_name in shared_modules:
    parts = pkg_name.split('.')[1:]
    student_pkg_path = os.path.join(student_app_path, *parts)
    student_py_path = student_pkg_path + '.py'
    
    if os.path.isdir(student_pkg_path) or os.path.exists(student_py_path):
        continue
    
    backend_pkg_path = os.path.join(backend_app_path, *parts)
    backend_py_path = backend_pkg_path + '.py'
    
    if os.path.isdir(backend_pkg_path):
        mod = types.ModuleType(pkg_name)
        mod.__path__ = [backend_pkg_path]
        mod.__package__ = pkg_name
        mod.__file__ = os.path.join(backend_pkg_path, '__init__.py')
        sys.modules[pkg_name] = mod
    elif os.path.exists(backend_py_path):
        import importlib.util
        spec = importlib.util.spec_from_file_location(pkg_name, backend_py_path)
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            mod.__package__ = pkg_name.rsplit('.', 1)[0] if '.' in pkg_name else pkg_name
            sys.modules[pkg_name] = mod
            try:
                spec.loader.exec_module(mod)
            except Exception:
                pass

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

TEST_DB_URL = "sqlite+aiosqlite:///./test_student.db"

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
        mock.close_all = AsyncMock()
        mock.health_check = AsyncMock(return_value=True)
        yield mock

@pytest.fixture
def mock_qdrant():
    with patch("app.rag.qdrant_client.qdrant_manager") as mock:
        mock.search = AsyncMock(return_value=[
            {"content": "测试内容", "metadata": {}, "score": 0.9, "content_type": "text", "image_path": ""}
        ])
        mock.search_hierarchical = AsyncMock(return_value=[
            {"content": "层级测试内容", "metadata": {}, "score": 0.85, "content_type": "text", "image_path": ""}
        ])
        yield mock

@pytest.fixture
def mock_embedding():
    with patch("app.rag.embedding.embedding_model") as mock:
        mock.embed = AsyncMock(return_value=[0.1] * 768)
        yield mock

@pytest.fixture
def mock_student_learning_memory():
    with patch("app.memory.student_learning_memory.student_learning_memory") as mock:
        mock.get_full_memory = AsyncMock(return_value={
            "learning_style": "视觉型",
            "preferences": {"question_type": "选择题"},
            "personality_traits": {},
            "progress_history": [],
            "weak_points": [
                {"topic": "分数加减法", "mastery_level": 0.3, "subject": "数学"},
                {"topic": "英语时态", "mastery_level": 0.5, "subject": "英语"}
            ],
            "total_knowledge_points": 10,
            "average_score": 72.5,
            "total_exams": 3
        })
        mock.update_memory = AsyncMock(return_value=True)
        yield mock
