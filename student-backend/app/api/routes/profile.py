from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any, Optional
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import Student, StudentMemory

router = APIRouter()

@router.get("/")
async def get_profile(student_id: int = Query(...)):
    async with async_session() as session:
        student_result = await session.execute(
            select(Student).where(Student.id == student_id)
        )
        student = student_result.scalar_one_or_none()
        if not student:
            raise HTTPException(status_code=404, detail="学生不存在")

        memory_result = await session.execute(
            select(StudentMemory).where(StudentMemory.student_id == student_id)
        )
        memory = memory_result.scalar_one_or_none()

        return {
            "student_id": student.id,
            "name": student.name,
            "grade": student.grade,
            "class_name": student.class_name,
            "weak_subjects": student.weak_subjects or [],
            "personality_traits": memory.personality_traits if memory else {},
            "learning_style": memory.learning_style if memory else "",
            "preferences": memory.preferences if memory else {},
            "progress_history": memory.progress_history if memory else []
        }

class ProfileUpdateRequest(BaseModel):
    student_id: int
    learning_style: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    personality_traits: Optional[Dict[str, Any]] = None

@router.put("/")
async def update_profile(request: ProfileUpdateRequest):
    async with async_session() as session:
        result = await session.execute(
            select(StudentMemory).where(StudentMemory.student_id == request.student_id)
        )
        memory = result.scalar_one_or_none()

        if memory:
            if request.learning_style is not None:
                memory.learning_style = request.learning_style
            if request.preferences is not None:
                memory.preferences = request.preferences
            if request.personality_traits is not None:
                memory.personality_traits = request.personality_traits
        else:
            memory = StudentMemory(
                student_id=request.student_id,
                learning_style=request.learning_style or "",
                preferences=request.preferences or {},
                personality_traits=request.personality_traits or {}
            )
            session.add(memory)

        await session.commit()
        return {"success": True, "message": "个人信息已更新"}
