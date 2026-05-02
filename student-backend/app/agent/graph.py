from langgraph.graph import StateGraph, END
from app.agent.state import StudentAgentState
from app.memory.student_learning_memory import student_learning_memory
from app.rag.self_rag import self_rag
from app.llm_client import llm_client_manager
from app.config import settings
from typing import Dict

class StudentAgentWorkflow:
    def __init__(self):
        self.llm = llm_client_manager.get_default_client()
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(StudentAgentState)
        workflow.add_node("inject_memory", self.inject_memory)
        workflow.add_node("analyze_intent", self.analyze_intent)
        workflow.add_node("rag_retrieve", self.rag_retrieve)
        workflow.add_node("query_weak_points", self.query_weak_points)
        workflow.add_node("update_profile", self.update_profile)
        workflow.add_node("generate_response", self.generate_response)

        workflow.set_entry_point("inject_memory")
        workflow.add_edge("inject_memory", "analyze_intent")
        workflow.add_conditional_edges("analyze_intent", self.route_intent, {
            "rag": "rag_retrieve",
            "weak_points": "query_weak_points",
            "update_profile": "update_profile",
            "generate": "generate_response"
        })
        workflow.add_edge("rag_retrieve", "generate_response")
        workflow.add_edge("query_weak_points", "generate_response")
        workflow.add_edge("update_profile", "generate_response")
        workflow.add_edge("generate_response", END)

        return workflow.compile()

    async def inject_memory(self, state: StudentAgentState) -> Dict:
        memory = await student_learning_memory.get_full_memory(state.student_id)
        return {"memory": memory, "weak_points": memory.get("weak_points", [])}

    async def analyze_intent(self, state: StudentAgentState) -> Dict:
        query = state.messages[-1]["content"] if state.messages else ""
        state.context["query"] = query
        return {"context": state.context}

    def route_intent(self, state: StudentAgentState) -> str:
        query = state.context.get("query", "").lower()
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

    async def rag_retrieve(self, state: StudentAgentState) -> Dict:
        query = state.context.get("query", "")
        result = await self_rag.retrieve(query)
        return {"retrieved_docs": result}

    async def query_weak_points(self, state: StudentAgentState) -> Dict:
        weak_points = state.weak_points
        if not weak_points:
            return {"retrieved_docs": []}

        topics = ", ".join([wp.get("topic", "") for wp in weak_points[:5]])
        client = llm_client_manager.get_default_client()
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": "你是一个友好的学习伙伴，针对学生的薄弱知识点提供鼓励性的讲解和学习建议。"},
                {"role": "user", "content": f"我的薄弱知识点有：{topics}。请给我一些针对性的学习建议和鼓励。"}
            ],
            temperature=0.7,
        )
        return {"retrieved_docs": [{"content": response.choices[0].message.content, "source": "weak_points_analysis"}]}

    async def update_profile(self, state: StudentAgentState) -> Dict:
        query = state.context.get("query", "")
        client = llm_client_manager.get_default_client()

        extract_response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{
                "role": "user",
                "content": f"从以下学生的话中提取他们想修改的个人信息（学习偏好或目标），返回JSON格式：{{\"learning_style\": \"\", \"preferences\": {{}}}}\n如果无法提取，返回空JSON：{{}}\n\n学生说：{query}"
            }],
            temperature=0,
        )

        import json
        try:
            updates = json.loads(extract_response.choices[0].message.content)
            if updates:
                await student_learning_memory.update_memory(state.student_id, updates)
                return {"profile_updated": True, "retrieved_docs": [{"content": "你的个人信息已更新！我会记住你的偏好的。", "source": "profile_update"}]}
        except (json.JSONDecodeError, KeyError):
            pass

        return {"retrieved_docs": []}

    async def generate_response(self, state: StudentAgentState) -> Dict:
        query = state.context.get("query", "")
        context_parts = []

        if state.memory:
            memory_text = f"学生信息：学习风格-{state.memory.get('learning_style', '未知')}, 偏好-{state.memory.get('preferences', {})}"
            context_parts.append(memory_text)

        if state.weak_points:
            weak_text = "薄弱知识点：" + ", ".join([wp.get("topic", "") for wp in state.weak_points[:5]])
            context_parts.append(weak_text)

        if state.retrieved_docs:
            doc_text = "\n".join([doc.get("content", "") for doc in state.retrieved_docs])
            context_parts.append(f"参考资料：\n{doc_text}")

        context = "\n\n".join(context_parts) if context_parts else ""

        system_prompt = """你是一个友好、鼓励性的AI学习伙伴，专门帮助乡村学校的学生学习。
你的特点：
1. 总是用鼓励的语气，让学生感到自信
2. 回答问题时优先基于提供的参考资料，减少错误信息
3. 如果知道学生的薄弱知识点，主动引导他们加强
4. 用简单易懂的语言解释复杂概念
5. 适时给出学习建议和小贴士"""

        messages = [{"role": "system", "content": system_prompt}]
        if context:
            messages.append({"role": "system", "content": f"当前上下文：\n{context}"})
        messages.extend(state.messages)

        response = await self.llm.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=messages,
            temperature=0.7,
        )
        return {"response": response.choices[0].message.content}

    async def run(self, messages: list, student_id: int = None) -> StudentAgentState:
        initial_state = StudentAgentState(messages=messages, student_id=student_id)
        result = await self.graph.ainvoke(initial_state)
        return result

student_agent_workflow = StudentAgentWorkflow()
