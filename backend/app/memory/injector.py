"""记忆注入器 - 按需加载记忆到对话上下文"""
import asyncio
from typing import Dict, Any, List, Optional
from app.memory.teacher_memory import teacher_memory_manager
from app.memory.student_memory import student_memory_manager
from app.memory.teaching_memory import teaching_memory_manager


class MemoryInjector:
    async def inject_initial(self) -> Dict[str, Any]:
        """对话初始化 - 仅注入教师工作记忆"""
        work_memory = await teacher_memory_manager.get_memory()
        return {"teacher_work_memory": work_memory}
    
    async def inject_student_memory(self, student_id: int) -> Optional[Dict[str, Any]]:
        """按需调用学生记忆"""
        memory = await student_memory_manager.get_memory(student_id)
        if memory:
            return {"student_memory": memory, "student_id": student_id}
        return None
    
    async def inject_teaching_memory(self) -> Dict[str, Any]:
        """按需调用教学记忆"""
        memory = await teaching_memory_manager.get_memory()
        return {"teaching_memory": memory}
    
    async def inject_all(self, student_id: int = None) -> Dict[str, Any]:
        """注入所有记忆"""
        tasks = [teacher_memory_manager.get_memory()]
        if student_id:
            tasks.append(student_memory_manager.get_memory(student_id))
        tasks.append(teaching_memory_manager.get_memory())
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return {
            "teacher_work": results[0] if not isinstance(results[0], Exception) else {},
            "student": results[1] if student_id and not isinstance(results[1], Exception) else {},
            "teaching": results[-1] if not isinstance(results[-1], Exception) else {},
        }


memory_injector = MemoryInjector()
