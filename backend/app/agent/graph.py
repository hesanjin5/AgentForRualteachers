from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.llm_client import llm_client_manager
from app.rag.qdrant_client import qdrant_manager


SYSTEM_PROMPT = """你是一位专业的乡村教师AI助手。你的职责是：
1. 帮助教师备课、生成教案
2. 分析学生学情，提供教学建议
3. 回答教学相关问题
4. 提供教育资源和工具支持

请用专业、亲切的语气回答问题。如果检索到了相关资料，请基于资料内容回答，并在回答中引用来源。"""


def _call_llm(messages, temperature=0.7):
    client = llm_client_manager.get_default_client()
    response = client.chat.completions.create(
        model=llm_client_manager.default_model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


async def inject_memory(state: AgentState) -> dict:
    return {"memory": state.get("memory", {})}


async def analyze_query(state: AgentState) -> dict:
    messages = state.get("messages", [])
    if messages:
        last_msg = messages[-1]
        query = last_msg.get("content", "") if isinstance(last_msg, dict) else str(last_msg)
    else:
        query = ""
    return {"context": {"query": query}}


def should_retrieve(state: AgentState) -> str:
    ctx = state.get("context", "")
    query = (ctx.get("query", "") if isinstance(ctx, dict) else ctx).lower()
    retrieve_keywords = ["教材", "课本", "知识点", "根据", "资料", "文档", "参考", "查找", "搜索"]
    tool_keywords = ["搜索", "查找", "search", "网上", "互联网"]
    if any(kw in query for kw in tool_keywords):
        return "tool"
    if any(kw in query for kw in retrieve_keywords):
        return "retrieve"
    return "generate"


async def retrieve_docs(state: AgentState) -> dict:
    query = state.get("context", "")
    try:
        docs = await qdrant_manager.search(query, top_k=5)
        return {"retrieved_docs": docs}
    except Exception as e:
        return {"retrieved_docs": [], "error": str(e)}


async def call_tool(state: AgentState) -> dict:
    return {"tool_calls": []}


async def generate_response(state: AgentState) -> dict:
    messages = state.get("messages", [])
    retrieved_docs = state.get("retrieved_docs", [])
    memory = state.get("memory", {})

    system_content = SYSTEM_PROMPT

    if memory:
        memory_str = ""
        if isinstance(memory, dict):
            for k, v in memory.items():
                memory_str += f"- {k}: {v}\n"
        else:
            memory_str = str(memory)
        if memory_str.strip():
            system_content += f"\n\n教师工作记忆:\n{memory_str}"

    if retrieved_docs:
        context_str = "\n\n".join([f"[来源{i+1}] {doc['content']}" for i, doc in enumerate(retrieved_docs) if doc.get("content")])
        if context_str:
            system_content += f"\n\n检索到的相关资料:\n{context_str}"

    llm_messages = [{"role": "system", "content": system_content}]
    for msg in messages:
        if isinstance(msg, dict):
            llm_messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
        else:
            llm_messages.append({"role": "user", "content": str(msg)})

    try:
        response_text = _call_llm(llm_messages)
    except Exception as e:
        response_text = f"抱歉，AI 服务暂时不可用，请稍后重试。错误信息：{str(e)}"

    return {"response": response_text}


class AgentWorkflow:
    def __init__(self):
        self.workflow = StateGraph(AgentState)
        self._build_graph()

    def _build_graph(self):
        self.workflow.add_node("inject_memory", inject_memory)
        self.workflow.add_node("analyze_query", analyze_query)
        self.workflow.add_node("retrieve_docs", retrieve_docs)
        self.workflow.add_node("call_tool", call_tool)
        self.workflow.add_node("generate_response", generate_response)

        self.workflow.set_entry_point("inject_memory")
        self.workflow.add_edge("inject_memory", "analyze_query")
        self.workflow.add_conditional_edges("analyze_query", should_retrieve, {
            "retrieve": "retrieve_docs",
            "tool": "call_tool",
            "generate": "generate_response",
        })
        self.workflow.add_edge("retrieve_docs", "generate_response")
        self.workflow.add_edge("call_tool", "generate_response")
        self.workflow.add_edge("generate_response", END)

    def compile(self):
        return self.workflow.compile()
