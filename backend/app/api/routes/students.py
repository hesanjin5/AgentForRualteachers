"""学生管理API路由"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
from app.database.connection import get_db
from app.database.models import Student, Exam, KnowledgePoint

router = APIRouter()


class StudentCreate(BaseModel):
    name: str
    grade: str
    class_name: str


@router.get("/")
async def list_students(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student))
    students = result.scalars().all()
    return [{"id": s.id, "name": s.name, "grade": s.grade, "class_name": s.class_name} for s in students]


@router.post("/")
async def create_student(data: StudentCreate, db: AsyncSession = Depends(get_db)):
    student = Student(name=data.name, grade=data.grade, class_name=data.class_name)
    db.add(student)
    await db.commit()
    return {"id": student.id, "name": student.name}


@router.get("/{student_id}")
async def get_student(student_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"id": student.id, "name": student.name, "grade": student.grade, "weak_subjects": student.weak_subjects}
