"""Tool基类"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseTool(ABC):
    """所有Tool的基类"""
    
    name: str = ""
    description: str = ""
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """执行Tool的具体逻辑"""
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        """返回Tool的schema描述"""
        return {
            "name": self.name,
            "description": self.description,
        }
