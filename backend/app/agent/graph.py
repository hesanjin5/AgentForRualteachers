"""LangGraph Agent工作流"""
from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.memory.injector import memory_injector
from app.rag.self_rag import self_rag
from app.tools.registry import tool_registry
from app.llm_client import llm_client_manager
from app.config import settings
from typing import Dict


class AgentWorkflow:
    def __init__(self):
        self.llm = llm_client_manager.get_default_client()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        workflow.add_node("inject_memory", self.inject_memory)
        workflow.add_node("analyze_query", self.analyze_query)
        workflow.add_node("retrieve_docs", self.retrieve_docs)
        workflow.add_node("generate_response", self.generate_response)
        workflow.add_node("call_tool", self.call_tool)
        
        workflow.set_entry_point("inject_memory")
        workflow.add_edge("inject_memory", "analyze_query")
        workflow.add_conditional_edges("analyze_query", self.should_retrieve, {"retrieve": "retrieve_docs", "tool": "call_tool", "generate": "generate_response"})
        workflow.add_edge("retrieve_docs", "generate_response")
        workflow.add_edge("call_tool", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
    async def inject_memory(self, state: AgentState) -> Dict:
        memory = await memory_injector.inject_initial()
        return {"memory": memory}
    
    async def analyze_query(self, state: AgentState) -> Dict:
        state.context["query"] = state.messages[-1]["content"] if state.messages else ""
        return {"context": state.context}
    
    async def retrieve_docs(self, state: AgentState) -> Dict:
        query = state.context.get("query", "")
        result = await self_rag.retrieve(query)
        return {"retrieved_docs": result}
    
    async def generate_response(self, state: AgentState) -> Dict:
        query = state.context.get("query", "")
        context = "\n".join([doc.get("content", "") for doc in state.retrieved_docs])
        result = await self_rag.execute(query)
        return {"response": result["response"], "retrieved_docs": result["contexts"]}
    
    async def call_tool(self, state: AgentState) -> Dict:
        return {"response": "Tool called"}
    
    def should_retrieve(self, state: AgentState) -> str:
        query = state.context.get("query", "").lower()
        if any(kw in query for kw in ["搜索", "查找", "search"]):
            return "tool"
        if any(kw in query for kw in ["教材", "课本", "知识点", "根据"]):
            return "retrieve"
        return "generate"
    
    async def run(self, messages: list) -> AgentState:
        initial_state = AgentState(messages=messages)
        result = await self.graph.ainvoke(initial_state)
        return result


agent_workflow = AgentWorkflow()
