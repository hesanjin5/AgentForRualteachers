"""Tool注册表"""
from typing import Dict, List, Optional, Any
from app.tools.base import BaseTool


class ToolRegistry:
    """全局Tool注册表"""
    
    _tools: Dict[str, BaseTool] = {}
    
    @classmethod
    def register(cls, tool: BaseTool) -> None:
        """注册一个Tool"""
        if not tool.name:
            raise ValueError("Tool must have a name")
        cls._tools[tool.name] = tool
    
    @classmethod
    def get(cls, name: str) -> Optional[BaseTool]:
        """获取指定的Tool"""
        return cls._tools.get(name)
    
    @classmethod
    def list_tools(cls) -> List[Dict[str, Any]]:
        """列出所有已注册的Tool"""
        return [tool.get_schema() for tool in cls._tools.values()]
    
    @classmethod
    async def execute(cls, name: str, **kwargs) -> Any:
        """执行指定的Tool"""
        tool = cls.get(name)
        if not tool:
            raise ValueError(f"Tool not found: {name}")
        return await tool.execute(**kwargs)


tool_registry = ToolRegistry()
