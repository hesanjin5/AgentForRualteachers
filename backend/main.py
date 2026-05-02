"""
乡村教师AI Agent应用 - FastAPI主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes import chat, upload, students, memory, tools, skills
from app.database.connection import init_db
from app.llm_client import llm_client_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await llm_client_manager.close_all()


app = FastAPI(
    title="乡村教师AI Agent",
    description="面向乡村教师的智能教学助手",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(students.router, prefix="/api/students", tags=["students"])
app.include_router(memory.router, prefix="/api/memory", tags=["memory"])
app.include_router(tools.router, prefix="/api/tools", tags=["tools"])
app.include_router(skills.router, prefix="/api/skills", tags=["skills"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
