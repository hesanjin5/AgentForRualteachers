"""数据库模型定义"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base


class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    grade = Column(String(20))
    class_name = Column(String(20))
    birth_date = Column(DateTime)
    characteristics = Column(JSON)
    weak_subjects = Column(JSON, default=[])
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    exams = relationship("Exam", back_populates="student")
    knowledge_points = relationship("KnowledgePoint", back_populates="student")
    memory = relationship("StudentMemory", back_populates="student", uselist=False)


class Exam(Base):
    __tablename__ = "exams"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    exam_name = Column(String(200))
    exam_date = Column(DateTime)
    subject = Column(String(50))
    total_score = Column(Float)
    obtained_score = Column(Float)
    wrong_questions = Column(JSON, default=[])
    created_at = Column(DateTime, server_default=func.now())
    
    student = relationship("Student", back_populates="exams")


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject = Column(String(50))
    topic = Column(String(200))
    mastery_level = Column(Float, default=0.0)
    last_tested = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    student = relationship("Student", back_populates="knowledge_points")


class StudyPlan(Base):
    __tablename__ = "study_plans"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject = Column(String(50))
    plan_content = Column(JSON)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, server_default=func.now())


class StudentMemory(Base):
    __tablename__ = "student_memories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    personality_traits = Column(JSON, default={})
    learning_style = Column(String(50))
    preferences = Column(JSON, default={})
    progress_history = Column(JSON, default=[])
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    student = relationship("Student", back_populates="memory")
