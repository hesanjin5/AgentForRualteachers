"""对话API路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from app.agent.graph import agent_workflow
from app.memory.injector import memory_injector

router = APIRouter()


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    student_id: int = None


class ChatResponse(BaseModel):
    response: str
    contexts: list = []


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        messages = [{"role": m.role, "content": m.content} for m in request.messages]
        result = await agent_workflow.run(messages)
        return ChatResponse(response=result.response, contexts=result.retrieved_docs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_conversation():
    memory = await memory_injector.inject_initial()
    return {"status": "started", "memory": memory}


@router.post("/end")
async def end_conversation():
    return {"status": "ended"}
