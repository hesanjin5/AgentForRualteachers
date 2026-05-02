from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import Student, KnowledgePoint, Exam
from app.llm_client import llm_client_manager
from app.config import settings

router = APIRouter()

@router.get("/weak-points")
async def get_weak_points(student_id: int = Query(...)):
    async with async_session() as session:
        result = await session.execute(
            select(KnowledgePoint).where(
                KnowledgePoint.student_id == student_id,
                KnowledgePoint.mastery_level < 0.6
            )
        )
        weak_points = result.scalars().all()
        by_subject = {}
        for kp in weak_points:
            if kp.subject not in by_subject:
                by_subject[kp.subject] = []
            by_subject[kp.subject].append({
                "topic": kp.topic,
                "mastery_level": kp.mastery_level,
                "notes": kp.notes or ""
            })
        return {"student_id": student_id, "weak_points": by_subject}

@router.get("/progress")
async def get_progress(student_id: int = Query(...)):
    async with async_session() as session:
        kp_result = await session.execute(
            select(KnowledgePoint).where(KnowledgePoint.student_id == student_id)
        )
        all_points = kp_result.scalars().all()
        total = len(all_points)
        mastered = len([kp for kp in all_points if kp.mastery_level >= 0.8])
        improving = len([kp for kp in all_points if 0.6 <= kp.mastery_level < 0.8])
        weak = len([kp for kp in all_points if kp.mastery_level < 0.6])

        exam_result = await session.execute(
            select(Exam).where(Exam.student_id == student_id)
        )
        exams = exam_result.scalars().all()
        avg_score = 0
        if exams:
            avg_score = sum(e.obtained_score / e.total_score * 100 for e in exams) / len(exams)

        return {
            "student_id": student_id,
            "total_knowledge_points": total,
            "mastered": mastered,
            "improving": improving,
            "weak": weak,
            "mastery_rate": mastered / total if total > 0 else 0,
            "average_score": round(avg_score, 1),
            "total_exams": len(exams)
        }

class PracticeRequest(BaseModel):
    student_id: int
    subject: str = ""
    topic: str = ""
    count: int = 3

@router.post("/practice")
async def generate_practice(request: PracticeRequest):
    async with async_session() as session:
        if request.topic:
            kp_result = await session.execute(
                select(KnowledgePoint).where(
                    KnowledgePoint.student_id == request.student_id,
                    KnowledgePoint.topic == request.topic
                )
            )
        else:
            kp_result = await session.execute(
                select(KnowledgePoint).where(
                    KnowledgePoint.student_id == request.student_id,
                    KnowledgePoint.mastery_level < 0.6
                ).limit(3)
            )
        weak_points = kp_result.scalars().all()

        if not weak_points:
            return {"questions": [], "message": "暂无薄弱知识点，继续保持！"}

        topics = ", ".join([kp.topic for kp in weak_points])
        client = llm_client_manager.get_default_client()
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{
                "role": "user",
                "content": f"请为以下知识点生成{request.count}道练习题，每题包含题目、4个选项、正确答案和解析：\n知识点：{topics}\n科目：{request.subject or '综合'}\n\n请用JSON格式返回：[{{\"question\": \"\", \"options\": [\"A. \", \"B. \", \"C. \", \"D. \"], \"answer\": \"A\", \"explanation\": \"\"}}]"
            }],
            temperature=0.7,
        )
        return {"questions": response.choices[0].message.content, "topics": topics}

@router.get("/wrong-questions")
async def get_wrong_questions(student_id: int = Query(...)):
    async with async_session() as session:
        result = await session.execute(
            select(Exam).where(Exam.student_id == student_id)
        )
        exams = result.scalars().all()
        all_wrong = []
        for exam in exams:
            for wq in (exam.wrong_questions or []):
                all_wrong.append({
                    "exam_name": exam.exam_name,
                    "subject": exam.subject,
                    "question": wq if isinstance(wq, str) else str(wq),
                    "exam_date": str(exam.exam_date) if exam.exam_date else ""
                })
        return {"student_id": student_id, "wrong_questions": all_wrong, "total": len(all_wrong)}
