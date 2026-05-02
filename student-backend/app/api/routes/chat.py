from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.agent.graph import student_agent_workflow

router = APIRouter()

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    student_id: int

class ChatResponse(BaseModel):
    response: str
    contexts: list = []

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        messages = [{"role": m.role, "content": m.content} for m in request.messages]
        result = await student_agent_workflow.run(messages, student_id=request.student_id)
        return ChatResponse(response=result.response, contexts=result.retrieved_docs)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
