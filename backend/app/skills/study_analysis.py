"""学情分析Skill"""
from typing import Dict, Any
from app.skills.base import BaseSkill
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import Student, Exam, KnowledgePoint


class StudyAnalysisSkill(BaseSkill):
    name = "study_analysis"
    description = "分析学生考试数据，生成学情报告和改进建议"
    
    async def execute(self, student_id: int = None) -> Dict[str, Any]:
        async with async_session() as session:
            if student_id:
                return await self._analyze_student(session, student_id)
            return await self._analyze_class(session)
    
    async def _analyze_student(self, session, student_id: int) -> Dict[str, Any]:
        student_result = await session.execute(select(Student).where(Student.id == student_id))
        student = student_result.scalar_one_or_none()
        if not student:
            return {"error": "Student not found"}
        
        exams_result = await session.execute(select(Exam).where(Exam.student_id == student_id))
        exams = exams_result.scalars().all()
        
        kp_result = await session.execute(select(KnowledgePoint).where(KnowledgePoint.student_id == student_id))
        knowledge_points = kp_result.scalars().all()
        
        weak_points = [kp for kp in knowledge_points if kp.mastery_level < 0.6]
        strong_points = [kp for kp in knowledge_points if kp.mastery_level >= 0.8]
        
        return {
            "student": student.name,
            "total_exams": len(exams),
            "avg_score": sum(e.obtained_score / e.total_score * 100 for e in exams) / len(exams) if exams else 0,
            "weak_knowledge_points": [{"topic": kp.topic, "mastery": kp.mastery_level} for kp in weak_points],
            "strong_knowledge_points": [{"topic": kp.topic, "mastery": kp.mastery_level} for kp in strong_points],
            "suggestions": self._generate_suggestions(weak_points, strong_points)
        }
    
    async def _analyze_class(self, session) -> Dict[str, Any]:
        students_result = await session.execute(select(Student))
        students = students_result.scalars().all()
        return {"total_students": len(students), "message": "班级整体分析"}
    
    def _generate_suggestions(self, weak, strong):
        suggestions = []
        for kp in weak:
            suggestions.append(f"加强'{kp.topic}'的学习，当前掌握度: {kp.mastery_level:.0%}")
        return suggestions
