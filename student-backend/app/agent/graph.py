from langgraph.graph import StateGraph, END
from app.agent.state import StudentAgentState
from app.memory.student_learning_memory import student_learning_memory
from app.rag.qdrant_client import qdrant_manager
from app.llm_client import llm_client_manager
from app.config import settings
from typing import Dict
import json


STUDENT_SYSTEM_PROMPT = """你是一个友好、鼓励性的AI学习伙伴，专门帮助乡村学校的学生学习。
你的特点：
1. 总是用鼓励的语气，让学生感到自信
2. 回答问题时优先基于提供的参考资料，减少错误信息
3. 如果知道学生的薄弱知识点，主动引导他们加强
4. 用简单易懂的语言解释复杂概念
5. 适时给出学习建议和小贴士"""


def _call_llm(messages, temperature=0.7):
    client = llm_client_manager.get_default_client()
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


async def inject_memory(state: StudentAgentState) -> dict:
    try:
        memory = await student_learning_memory.get_full_memory(state.get("student_id"))
        return {"memory": memory, "weak_points": memory.get("weak_points", [])}
    except Exception:
        return {"memory": {}, "weak_points": []}


async def analyze_intent(state: StudentAgentState) -> dict:
    messages = state.get("messages", [])
    query = messages[-1].get("content", "") if messages else ""
    context = state.get("context", {})
    context["query"] = query
    return {"context": context}


def route_intent(state: StudentAgentState) -> str:
    query = state.get("context", {}).get("query", "").lower()
    profile_keywords = ["喜欢", "偏好", "目标", "改成", "修改", "更新", "换成", "想用"]
    weak_keywords = ["薄弱", "弱点", "不会", "不懂", "复习", "加强", "练习", "错题", "提高"]
    rag_keywords = ["教材", "课本", "知识点", "根据", "什么是", "怎么", "为什么", "如何", "讲解", "解释"]
    if any(kw in query for kw in profile_keywords):
        return "update_profile"
    if any(kw in query for kw in weak_keywords):
        return "weak_points"
    if any(kw in query for kw in rag_keywords):
        return "rag"
    return "generate"


async def rag_retrieve(state: StudentAgentState) -> dict:
    query = state.get("context", {}).get("query", "")
    try:
        docs = await qdrant_manager.search(query, top_k=5)
        return {"retrieved_docs": docs}
    except Exception:
        return {"retrieved_docs": []}


async def query_weak_points(state: StudentAgentState) -> dict:
    weak_points = state.get("weak_points", [])
    if not weak_points:
        return {"retrieved_docs": []}
    topics = ", ".join([wp.get("topic", "") for wp in weak_points[:5]])
    try:
        advice = _call_llm([
            {"role": "system", "content": "你是一个友好的学习伙伴，针对学生的薄弱知识点提供鼓励性的讲解和学习建议。"},
            {"role": "user", "content": f"我的薄弱知识点有：{topics}。请给我一些针对性的学习建议和鼓励。"}
        ])
        return {"retrieved_docs": [{"content": advice, "source": "weak_points_analysis"}]}
    except Exception:
        return {"retrieved_docs": []}


async def update_profile(state: StudentAgentState) -> dict:
    query = state.get("context", {}).get("query", "")
    try:
        extract_text = _call_llm([{
            "role": "user",
            "content": f"从以下学生的话中提取他们想修改的个人信息（学习偏好或目标），返回JSON格式：{{\"learning_style\": \"\", \"preferences\": {{}}}}\n如果无法提取，返回空JSON：{{}}\n\n学生说：{query}"
        }], temperature=0)
        updates = json.loads(extract_text)
        if updates:
            student_id = state.get("student_id")
            if student_id:
                await student_learning_memory.update_memory(student_id, updates)
                return {"profile_updated": True, "retrieved_docs": [{"content": "你的个人信息已更新！我会记住你的偏好的。", "source": "profile_update"}]}
    except (json.JSONDecodeError, KeyError):
        pass
    return {"retrieved_docs": []}


async def generate_response(state: StudentAgentState) -> dict:
    messages = state.get("messages", [])
    memory = state.get("memory", {})
    weak_points = state.get("weak_points", [])
    retrieved_docs = state.get("retrieved_docs", [])

    context_parts = []
    if memory:
        context_parts.append(f"学生信息：学习风格-{memory.get('learning_style', '未知')}, 偏好-{memory.get('preferences', {})}")
    if weak_points:
        context_parts.append("薄弱知识点：" + ", ".join([wp.get("topic", "") for wp in weak_points[:5]]))
    if retrieved_docs:
        doc_text = "\n".join([doc.get("content", "") for doc in retrieved_docs])
        context_parts.append(f"参考资料：\n{doc_text}")

    context = "\n\n".join(context_parts)
    system_content = STUDENT_SYSTEM_PROMPT
    if context:
        system_content += f"\n\n当前上下文：\n{context}"

    llm_messages = [{"role": "system", "content": system_content}]
    for msg in messages:
        if isinstance(msg, dict):
            llm_messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})

    try:
        response_text = _call_llm(llm_messages)
    except Exception as e:
        response_text = f"抱歉，AI 服务暂时不可用，请稍后重试。错误信息：{str(e)}"

    return {"response": response_text}


class StudentAgentWorkflow:
    def __init__(self):
        self.workflow = StateGraph(dict)
        self._build_graph()
        self.graph = self.workflow.compile()

    def _build_graph(self):
        self.workflow.add_node("inject_memory", inject_memory)
        self.workflow.add_node("analyze_intent", analyze_intent)
        self.workflow.add_node("rag_retrieve", rag_retrieve)
        self.workflow.add_node("query_weak_points", query_weak_points)
        self.workflow.add_node("update_profile", update_profile)
        self.workflow.add_node("generate_response", generate_response)

        self.workflow.set_entry_point("inject_memory")
        self.workflow.add_edge("inject_memory", "analyze_intent")
        self.workflow.add_conditional_edges("analyze_intent", route_intent, {
            "rag": "rag_retrieve",
            "weak_points": "query_weak_points",
            "update_profile": "update_profile",
            "generate": "generate_response"
        })
        self.workflow.add_edge("rag_retrieve", "generate_response")
        self.workflow.add_edge("query_weak_points", "generate_response")
        self.workflow.add_edge("update_profile", "generate_response")
        self.workflow.add_edge("generate_response", END)

    async def run(self, messages: list, student_id: int = None) -> dict:
        initial_state = {
            "messages": messages,
            "student_id": student_id,
            "context": {},
            "memory": {},
            "weak_points": [],
            "retrieved_docs": [],
            "tool_calls": [],
            "response": "",
            "needs_reflection": False,
            "profile_updated": False,
        }
        result = await self.graph.ainvoke(initial_state)
        return result


student_agent_workflow = StudentAgentWorkflow()
