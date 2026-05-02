"""教师工作记忆 - 存储在JSON文件"""
import json
import os
import asyncio
from typing import Dict, Any
from app.config import settings


class TeacherMemoryManager:
    def __init__(self):
        self.file_path = os.path.join(settings.MEMORY_DIR, "teacher_work.json")
    
    def _ensure_file(self):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        if not os.path.exists(self.file_path):
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump({"tasks": [], "preferences": {}, "current_context": {}}, f, ensure_ascii=False, indent=2)
    
    async def get_memory(self) -> Dict[str, Any]:
        await asyncio.to_thread(self._ensure_file)
        def _read():
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return await asyncio.to_thread(_read)
    
    async def update_memory(self, data: Dict[str, Any]) -> bool:
        await asyncio.to_thread(self._ensure_file)
        def _write():
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        await asyncio.to_thread(_write)
        return True
    
    async def append_task(self, task: Dict[str, Any]) -> bool:
        memory = await self.get_memory()
        memory["tasks"].append(task)
        return await self.update_memory(memory)


teacher_memory_manager = TeacherMemoryManager()
