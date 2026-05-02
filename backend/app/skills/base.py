"""Skill基类"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseSkill(ABC):
    name: str = ""
    description: str = ""
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        return {"name": self.name, "description": self.description}
