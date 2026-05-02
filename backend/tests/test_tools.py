import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.tools.base import BaseTool
from app.tools.registry import ToolRegistry, tool_registry
from app.tools.web_search import WebSearchTool
from app.tools.image_understanding import ImageUnderstandingTool
from app.tools.tavily_search import TavilySearchTool
from app.tools.jina_reader import JinaReaderTool


class TestBaseTool:
    def test_base_tool_schema(self):
        class MockTool(BaseTool):
            name = "mock_tool"
            description = "A mock tool"
            async def execute(self, **kwargs):
                return {}
        
        tool = MockTool()
        schema = tool.get_schema()
        assert schema["name"] == "mock_tool"
        assert schema["description"] == "A mock tool"

    def test_base_tool_abstract(self):
        with pytest.raises(TypeError):
            BaseTool()


class TestWebSearchTool:
    @pytest.mark.asyncio
    async def test_execute_success(self):
        tool = WebSearchTool(api_key="test", search_engine="google")
        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "items": [
                    {"title": "Test", "snippet": "Test snippet", "link": "https://test.com"}
                ]
            }
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client_cls.return_value = mock_client
            
            result = await tool.execute(query="test query")
            assert "query" in result
            assert result["query"] == "test query"

    @pytest.mark.asyncio
    async def test_execute_error(self):
        tool = WebSearchTool(api_key="test")
        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client.get = AsyncMock(side_effect=Exception("Network error"))
            mock_client_cls.return_value = mock_client
            
            result = await tool.execute(query="test")
            assert "error" in result


class TestOCRTool:
    @pytest.mark.asyncio
    async def test_execute_no_input(self):
        with patch.dict("sys.modules", {"pytesseract": MagicMock(), "PIL": MagicMock(), "PIL.Image": MagicMock()}):
            from app.tools.ocr import OCRTool
            tool = OCRTool()
            result = await tool.execute()
            assert result["success"] is False
            assert "需要提供" in result["error"]


class TestImageUnderstandingTool:
    @pytest.mark.asyncio
    async def test_execute_with_base64(self):
        with patch("app.tools.image_understanding.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "图片描述"
            mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
            mock_mgr.get_multimodal_client.return_value = mock_client
            
            from app.tools.image_understanding import ImageUnderstandingTool
            tool = ImageUnderstandingTool()
            result = await tool.execute(image_base64="fake_base64_data")
            assert result["success"] is True
            assert result["description"] == "图片描述"

    @pytest.mark.asyncio
    async def test_execute_error(self):
        with patch("app.tools.image_understanding.llm_client_manager") as mock_mgr:
            mock_client = AsyncMock()
            mock_client.chat.completions.create = AsyncMock(side_effect=Exception("API Error"))
            mock_mgr.get_multimodal_client.return_value = mock_client
            
            from app.tools.image_understanding import ImageUnderstandingTool
            tool = ImageUnderstandingTool()
            result = await tool.execute(image_base64="fake")
            assert result["success"] is False


class TestTavilySearchTool:
    @pytest.mark.asyncio
    async def test_execute_no_api_key(self):
        with patch("app.tools.tavily_search.settings") as mock_settings:
            mock_settings.TAVILY_API_KEY = ""
            tool = TavilySearchTool()
            result = await tool.execute(query="test")
            assert "error" in result

    @pytest.mark.asyncio
    async def test_execute_success(self):
        with patch("app.tools.tavily_search.settings") as mock_settings:
            mock_settings.TAVILY_API_KEY = "test_key"
            tool = TavilySearchTool()
            with patch("httpx.AsyncClient") as mock_client_cls:
                mock_response = MagicMock()
                mock_response.status_code = 200
                mock_response.json.return_value = {
                    "answer": "Test answer",
                    "results": [{"title": "Test", "url": "https://test.com", "content": "Content", "score": 0.9}]
                }
                mock_client = AsyncMock()
                mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                mock_client.__aexit__ = AsyncMock(return_value=False)
                mock_client.post = AsyncMock(return_value=mock_response)
                mock_client_cls.return_value = mock_client
                
                result = await tool.execute(query="test")
                assert "answer" in result


class TestJinaReaderTool:
    @pytest.mark.asyncio
    async def test_execute_no_api_key(self):
        with patch("app.tools.jina_reader.settings") as mock_settings:
            mock_settings.JINA_API_KEY = ""
            tool = JinaReaderTool()
            result = await tool.execute(url="https://test.com")
            assert "error" in result


class TestToolRegistry:
    def test_register_and_get(self):
        registry = ToolRegistry()
        tool = WebSearchTool()
        registry.register(tool)
        assert registry.get("web_search") is not None

    def test_register_no_name(self):
        registry = ToolRegistry()
        with pytest.raises(ValueError):
            class NoNameTool(BaseTool):
                name = ""
                description = "test"
                async def execute(self, **kwargs):
                    return {}
            registry.register(NoNameTool())

    def test_get_nonexistent(self):
        registry = ToolRegistry()
        assert registry.get("nonexistent") is None

    def test_list_tools(self):
        registry = ToolRegistry()
        tool = WebSearchTool()
        registry.register(tool)
        tools = registry.list_tools()
        assert len(tools) >= 1
        assert any(t["name"] == "web_search" for t in tools)

    @pytest.mark.asyncio
    async def test_execute_nonexistent(self):
        registry = ToolRegistry()
        with pytest.raises(ValueError, match="Tool not found"):
            await registry.execute("nonexistent")
