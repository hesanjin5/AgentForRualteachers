"""Self-RAG核心实现"""
from typing import Dict, Any, List
from app.config import settings
from app.rag.qdrant_client import qdrant_manager
from app.llm_client import llm_client_manager


class SelfRAG:
    def __init__(self):
        self.llm = llm_client_manager.get_default_client()
    
    async def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        from app.rag.embedding import embedding_model
        vector = await embedding_model.embed(query)
        return await qdrant_manager.search_hierarchical(vector, top_k=top_k)
    
    async def generate(self, query: str, context: str) -> str:
        response = await self.llm.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": "你是乡村教师的AI助手，基于提供的上下文回答问题。如果上下文不足，请明确说明。"},
                {"role": "user", "content": f"上下文:\n{context}\n\n问题: {query}"}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    
    async def reflect(self, query: str, response: str, context: str) -> Dict[str, Any]:
        reflection_prompt = f"""
        评估以下回答是否满足问题要求，是否基于上下文，是否存在幻觉。
        
        问题: {query}
        回答: {response}
        上下文: {context[:500]}...
        
        请评估:
        1. is_supported: 回答是否被上下文支持 (true/false)
        2. is_relevant: 回答是否相关 (true/false)
        3. needs_retrieval: 是否需要重新检索 (true/false)
        4. score: 质量评分 (0-1)
        """
        response_obj = await self.llm.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{"role": "user", "content": reflection_prompt}],
            temperature=0,
        )
        return {"reflection": response_obj.choices[0].message.content}
    
    async def execute(self, query: str) -> Dict[str, Any]:
        contexts = await self.retrieve(query)
        context_text = "\n".join([c["content"] for c in contexts])
        response = await self.generate(query, context_text)
        reflection = await self.reflect(query, response, context_text)
        
        if reflection.get("needs_retrieval"):
            contexts = await self.retrieve(query, top_k=10)
            context_text = "\n".join([c["content"] for c in contexts])
            response = await self.generate(query, context_text)
        
        return {"response": response, "contexts": contexts, "reflection": reflection}


self_rag = SelfRAG()
