"""Tavily AI搜索工具"""
from typing import Any, Dict, List
from app.tools.base import BaseTool
from app.config import settings
import httpx


class TavilySearchTool(BaseTool):
    name = "tavily_search"
    description = "使用Tavily AI搜索引擎获取高质量搜索结果"
    
    async def execute(self, query: str, max_results: int = 5, search_depth: str = "basic") -> Dict[str, Any]:
        """执行Tavily搜索"""
        if not settings.TAVILY_API_KEY:
            return {"error": "TAVILY_API_KEY未配置", "results": []}
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": settings.TAVILY_API_KEY,
                        "query": query,
                        "max_results": max_results,
                        "search_depth": search_depth,
                        "include_answer": True,
                    }
                )
                if response.status_code == 200:
                    data = response.json()
                    results = []
                    for item in data.get("results", []):
                        results.append({
                            "title": item.get("title"),
                            "url": item.get("url"),
                            "content": item.get("content"),
                            "score": item.get("score"),
                        })
                    return {
                        "query": query,
                        "answer": data.get("answer", ""),
                        "results": results,
                    }
                else:
                    return {"error": f"Tavily API返回错误: {response.status_code}", "results": []}
        except Exception as e:
            return {"error": str(e), "results": []}
