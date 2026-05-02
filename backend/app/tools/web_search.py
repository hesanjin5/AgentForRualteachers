"""Web搜索工具"""
from typing import Any, Dict
from app.tools.base import BaseTool
import httpx


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "搜索互联网获取最新信息"
    
    def __init__(self, api_key: str = "", search_engine: str = "google"):
        self.api_key = api_key
        self.search_engine = search_engine
    
    async def execute(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """执行Web搜索"""
        results = []
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                if self.search_engine == "google":
                    response = await client.get(
                        "https://www.googleapis.com/customsearch/v1",
                        params={
                            "key": self.api_key,
                            "cx": "YOUR_CX",
                            "q": query,
                            "num": num_results
                        }
                    )
                    if response.status_code == 200:
                        data = response.json()
                        for item in data.get("items", []):
                            results.append({
                                "title": item.get("title"),
                                "snippet": item.get("snippet"),
                                "url": item.get("link")
                            })
        except Exception as e:
            return {"error": str(e), "results": []}
        
        return {"query": query, "results": results}
