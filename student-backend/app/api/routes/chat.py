from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.agent.graph import student_agent_workflow

router = APIRouter()


class ChatRequest(BaseModel):
    messages: List[dict]
    student_id: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    used_rag: bool = False


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        result = await student_agent_workflow.run(
            messages=request.messages,
            student_id=request.student_id,
        )
        used_rag = bool(result.get("retrieved_docs"))
        return ChatResponse(
            response=result.get("response", "抱歉，我无法生成回答。"),
            used_rag=used_rag,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
