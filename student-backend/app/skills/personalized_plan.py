from typing import Dict, Any
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import KnowledgePoint, StudentMemory, Exam
from app.llm_client import llm_client_manager
from app.config import settings

class PersonalizedPlanSkill:
    name = "personalized_plan"
    description = "基于学生当前水平和目标，生成个性化学习路线"

    async def execute(self, student_id: int) -> Dict[str, Any]:
        async with async_session() as session:
            kp_result = await session.execute(
                select(KnowledgePoint).where(KnowledgePoint.student_id == student_id)
            )
            knowledge_points = kp_result.scalars().all()

            memory_result = await session.execute(
                select(StudentMemory).where(StudentMemory.student_id == student_id)
            )
            memory = memory_result.scalar_one_or_none()

            exam_result = await session.execute(
                select(Exam).where(Exam.student_id == student_id)
            )
            exams = exam_result.scalars().all()

            weak = [kp for kp in knowledge_points if kp.mastery_level < 0.6]
            medium = [kp for kp in knowledge_points if 0.6 <= kp.mastery_level < 0.8]
            strong = [kp for kp in knowledge_points if kp.mastery_level >= 0.8]

            avg_score = sum(e.obtained_score / e.total_score * 100 for e in exams) / len(exams) if exams else 0
            learning_style = memory.learning_style if memory else "未知"
            preferences = memory.preferences if memory else {}

            client = llm_client_manager.get_default_client()
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{
                    "role": "user",
                    "content": f"""请为这位学生制定个性化学习计划：

当前水平：
- 平均成绩：{avg_score:.1f}分
- 已掌握知识点：{len(strong)}个
- 进步中知识点：{len(medium)}个
- 薄弱知识点：{len(weak)}个（{', '.join([kp.topic for kp in weak[:5]])}）

学习风格：{learning_style}
学习偏好：{preferences}

请生成：
1. 本周学习重点（按优先级排序）
2. 每日学习时间建议
3. 具体学习步骤
4. 预期目标

用鼓励的语气，适合中小学生阅读。"""
                }],
                temperature=0.7,
            )

            return {"plan": response.choices[0].message.content}

personalized_plan_skill = PersonalizedPlanSkill()
