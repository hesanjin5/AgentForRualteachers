from typing import Dict, Any, List
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import KnowledgePoint
from app.llm_client import llm_client_manager
from app.config import settings

class WeakPointDrillSkill:
    name = "weak_point_drill"
    description = "查询学生薄弱知识点，生成针对性讲解和练习"

    async def execute(self, student_id: int, subject: str = "") -> Dict[str, Any]:
        async with async_session() as session:
            query = select(KnowledgePoint).where(
                KnowledgePoint.student_id == student_id,
                KnowledgePoint.mastery_level < 0.6
            )
            if subject:
                query = query.where(KnowledgePoint.subject == subject)

            result = await session.execute(query)
            weak_points = result.scalars().all()

            if not weak_points:
                return {"message": "太棒了！你没有薄弱知识点，继续保持！", "drills": []}

            topics = [f"{kp.topic}(掌握度:{kp.mastery_level:.0%})" for kp in weak_points]
            topics_text = "、".join(topics)

            client = llm_client_manager.get_default_client()
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{
                    "role": "user",
                    "content": f"请为以下薄弱知识点生成详细讲解和练习：\n{topics_text}\n\n要求：\n1. 每个知识点给出简单易懂的讲解\n2. 每个知识点出2道练习题（含答案和解析）\n3. 用鼓励的语气\n4. 适合中小学生理解"
                }],
                temperature=0.7,
            )

            return {
                "weak_points": [{"topic": kp.topic, "mastery": kp.mastery_level, "subject": kp.subject} for kp in weak_points],
                "drill_content": response.choices[0].message.content
            }

weak_point_drill_skill = WeakPointDrillSkill()
