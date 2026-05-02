from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import Student

router = APIRouter()

class LoginRequest(BaseModel):
    name: str
    class_name: str

class LoginResponse(BaseModel):
    student_id: int
    name: str
    grade: str
    class_name: str

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    async with async_session() as session:
        result = await session.execute(
            select(Student).where(Student.name == request.name, Student.class_name == request.class_name)
        )
        student = result.scalar_one_or_none()
        if not student:
            raise HTTPException(status_code=404, detail="未找到该学生，请检查姓名和班级")
        return LoginResponse(
            student_id=student.id,
            name=student.name,
            grade=student.grade or "",
            class_name=student.class_name or ""
        )
