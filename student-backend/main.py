import sys
import os

_backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
if _backend_path not in sys.path:
    sys.path.append(_backend_path)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database.connection import init_db
from app.llm_client import llm_client_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await llm_client_manager.close_all()


app = FastAPI(
    title="学生AI学习助手",
    description="面向学生的智能学习助手",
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

from app.api.routes import auth, chat, learning, profile

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(learning.router, prefix="/api/learning", tags=["learning"])
app.include_router(profile.router, prefix="/api/profile", tags=["profile"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
