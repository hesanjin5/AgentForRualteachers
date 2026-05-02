"""教案PPT生成Skill"""
from typing import Dict, Any
from app.skills.base import BaseSkill
from app.llm_client import llm_client_manager
from app.config import settings


class LessonPlanSkill(BaseSkill):
    name = "lesson_plan"
    description = "根据教学目标和学生情况自动生成教案和PPT大纲"
    
    async def execute(self, subject: str = "", grade: str = "", topic: str = "", objectives: str = "") -> Dict[str, Any]:
        llm = llm_client_manager.get_default_client()
        
        prompt = f"""
        请生成一份教案和PPT大纲：
        科目: {subject}
        年级: {grade}
        主题: {topic}
        教学目标: {objectives}
        
        请返回JSON格式:
        {{
            "lesson_plan": {{
                "objectives": [],
                "key_points": [],
                "difficult_points": [],
                "teaching_steps": [],
                "homework": []
            }},
            "ppt_outline": {{
                "slides": [
                    {{"title": "", "content": []}}
                ]
            }}
        }}
        """
        
        response = await llm.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        
        return {"lesson_plan": response.choices[0].message.content}
