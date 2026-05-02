from typing import Dict, Any, List, Optional
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import StudentMemory, KnowledgePoint, Exam

class StudentLearningMemory:
    async def get_full_memory(self, student_id: int) -> Dict[str, Any]:
        async with async_session() as session:
            memory_result = await session.execute(
                select(StudentMemory).where(StudentMemory.student_id == student_id)
            )
            memory = memory_result.scalar_one_or_none()

            kp_result = await session.execute(
                select(KnowledgePoint).where(KnowledgePoint.student_id == student_id)
            )
            knowledge_points = kp_result.scalars().all()

            weak_points = [
                {"topic": kp.topic, "mastery_level": kp.mastery_level, "subject": kp.subject}
                for kp in knowledge_points if kp.mastery_level < 0.6
            ]

            exam_result = await session.execute(
                select(Exam).where(Exam.student_id == student_id)
            )
            exams = exam_result.scalars().all()
            avg_score = sum(e.obtained_score / e.total_score * 100 for e in exams) / len(exams) if exams else 0

            return {
                "learning_style": memory.learning_style if memory else "",
                "preferences": memory.preferences if memory else {},
                "personality_traits": memory.personality_traits if memory else {},
                "progress_history": memory.progress_history if memory else [],
                "weak_points": weak_points,
                "total_knowledge_points": len(knowledge_points),
                "average_score": round(avg_score, 1),
                "total_exams": len(exams)
            }

    async def update_memory(self, student_id: int, updates: Dict[str, Any]) -> bool:
        async with async_session() as session:
            result = await session.execute(
                select(StudentMemory).where(StudentMemory.student_id == student_id)
            )
            memory = result.scalar_one_or_none()

            if memory:
                for key, value in updates.items():
                    if hasattr(memory, key) and value:
                        setattr(memory, key, value)
            else:
                memory = StudentMemory(student_id=student_id, **updates)
                session.add(memory)

            await session.commit()
            return True

student_learning_memory = StudentLearningMemory()
