from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.agent.graph import AgentWorkflow

router = APIRouter()

workflow = AgentWorkflow()
agent = workflow.compile()


class ChatRequest(BaseModel):
    messages: List[dict]
    student_id: Optional[int] = None


class ChatResponse(BaseModel):
    response: str
    used_rag: bool = False
    sources: List[dict] = []


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        state = {
            "messages": request.messages,
            "context": "",
            "current_student_id": request.student_id,
            "memory": {},
            "retrieved_docs": [],
            "tool_calls": [],
            "response": "",
            "needs_reflection": False,
        }
        result = await agent.ainvoke(state)
        used_rag = bool(result.get("retrieved_docs"))
        sources = []
        if used_rag:
            for doc in result.get("retrieved_docs", []):
                sources.append({
                    "content": doc.get("content", "")[:200],
                    "score": doc.get("score", 0),
                    "metadata": doc.get("metadata", {}),
                })
        return ChatResponse(
            response=result.get("response", "抱歉，我无法生成回答。"),
            used_rag=used_rag,
            sources=sources,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_conversation():
    return {"status": "started"}


@router.post("/end")
async def end_conversation():
    return {"status": "ended"}
