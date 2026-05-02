"""Skill注册表"""
from typing import Dict, List
from app.skills.base import BaseSkill


class SkillRegistry:
    _skills: Dict[str, BaseSkill] = {}
    
    @classmethod
    def register(cls, skill: BaseSkill):
        cls._skills[skill.name] = skill
    
    @classmethod
    def get(cls, name: str):
        return cls._skills.get(name)
    
    @classmethod
    def list_skills(cls):
        return [s.get_schema() for s in cls._skills.values()]
    
    @classmethod
    async def execute(cls, name: str, **kwargs):
        skill = cls.get(name)
        if not skill:
            raise ValueError(f"Skill not found: {name}")
        return await skill.execute(**kwargs)


skill_registry = SkillRegistry()
