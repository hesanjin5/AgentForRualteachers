"""学生个性记忆 - 存储在SQL数据库"""
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import StudentMemory
from typing import Dict, Any, Optional


class StudentMemoryManager:
    async def get_memory(self, student_id: int) -> Optional[Dict[str, Any]]:
        async with async_session() as session:
            result = await session.execute(select(StudentMemory).where(StudentMemory.student_id == student_id))
            memory = result.scalar_one_or_none()
            if memory:
                return {
                    "personality_traits": memory.personality_traits,
                    "learning_style": memory.learning_style,
                    "preferences": memory.preferences,
                    "progress_history": memory.progress_history,
                }
            return None
    
    async def update_memory(self, student_id: int, memory_data: Dict[str, Any]) -> bool:
        async with async_session() as session:
            result = await session.execute(select(StudentMemory).where(StudentMemory.student_id == student_id))
            memory = result.scalar_one_or_none()
            if memory:
                for key, value in memory_data.items():
                    setattr(memory, key, value)
            else:
                memory = StudentMemory(student_id=student_id, **memory_data)
                session.add(memory)
            await session.commit()
            return True


student_memory_manager = StudentMemoryManager()
