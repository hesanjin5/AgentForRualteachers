from fastapi import APIRouter
from app.tools.registry import tool_registry, tool_registry as registry
from app.tools.web_search import WebSearchTool
from app.tools.ocr import OCRTool
from app.tools.image_understanding import ImageUnderstandingTool
from app.tools.tavily_search import TavilySearchTool
from app.tools.jina_reader import JinaReaderTool

router = APIRouter()

registry = tool_registry
registry.register(WebSearchTool())
registry.register(OCRTool())
registry.register(ImageUnderstandingTool())
registry.register(TavilySearchTool())
registry.register(JinaReaderTool())
