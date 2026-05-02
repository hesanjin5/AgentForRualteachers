"""Jina网页阅读工具"""
from typing import Any, Dict
from app.tools.base import BaseTool
from app.config import settings
import httpx


class JinaReaderTool(BaseTool):
    name = "jina_reader"
    description = "使用Jina Reader抓取网页内容并转换为LLM友好的文本"
    
    async def execute(self, url: str) -> Dict[str, Any]:
        """使用Jina Reader读取网页内容"""
        if not settings.JINA_API_KEY:
            return {"error": "JINA_API_KEY未配置", "content": ""}
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"https://r.jina.ai/{url}",
                    headers={
                        "Authorization": f"Bearer {settings.JINA_API_KEY}",
                        "Accept": "application/json",
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "success": True,
                        "url": url,
                        "title": data.get("data", {}).get("title", ""),
                        "content": data.get("data", {}).get("content", ""),
                        "description": data.get("data", {}).get("description", ""),
                    }
                else:
                    return {"error": f"Jina Reader返回错误: {response.status_code}", "content": ""}
        except Exception as e:
            return {"error": str(e), "content": ""}
