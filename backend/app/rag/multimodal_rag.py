"""多模态Self-RAG核心实现"""
from typing import Dict, Any, List
from app.config import settings
from app.rag.qdrant_client import qdrant_manager
from app.rag.multimodal_embedding import multimodal_embedding_model
from app.llm_client import llm_client_manager


class MultimodalSelfRAG:
    def __init__(self):
        self.llm = llm_client_manager.get_default_client()
    
    async def retrieve_text(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """检索文本内容"""
        vector = await multimodal_embedding_model.embed_text(query)
        return await qdrant_manager.search_hierarchical(vector, top_k=top_k)
    
    async def retrieve_images(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """检索与查询相关的图片"""
        vector = await multimodal_embedding_model.embed_text(query)
        return await qdrant_manager.search_by_type(vector, content_type="image", limit=top_k)
    
    async def retrieve_multimodal(self, query: str, top_k: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """多模态检索 - 同时检索文本和图片"""
        vector = await multimodal_embedding_model.embed_text(query)
        return await qdrant_manager.search_multimodal(vector, top_k=top_k)
    
    async def generate(self, query: str, context: str, image_contexts: List[str] = None) -> str:
        """基于文本和图片上下文生成回答"""
        system_prompt = "你是乡村教师的AI助手，基于提供的上下文和图片信息回答问题。如果上下文不足，请明确说明。"
        
        user_content = [{"type": "text", "text": f"文本上下文:\n{context}\n\n"}]
        
        if image_contexts:
            image_text = "相关图片描述:\n" + "\n".join([f"- {img}" for img in image_contexts])
            user_content.append({"type": "text", "text": image_text})
        
        user_content.append({"type": "text", "text": f"问题: {query}"})
        
        response = await self.llm.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    
    async def generate_multimodal_response(self, query: str, image_path: str = None, image_base64: str = None) -> str:
        """使用多模态LLM生成包含图片理解的回答"""
        multimodal_client = llm_client_manager.get_multimodal_client()
        
        if image_path and not image_base64:
            import base64
            with open(image_path, "rb") as f:
                image_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        messages = [
            {"role": "system", "content": "你是乡村教师的AI助手，能够理解图片内容并结合文本回答问题。"}
        ]
        
        user_content = [{"type": "text", "text": f"问题: {query}"}]
        
        if image_base64:
            user_content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
            })
        
        messages.append({"role": "user", "content": user_content})
        
        response = await multimodal_client.chat.completions.create(
            model=settings.MULTIMODAL_MODEL,
            messages=messages,
            max_tokens=2000,
        )
        return response.choices[0].message.content
    
    async def reflect(self, query: str, response: str, context: str) -> Dict[str, Any]:
        """评估回答质量"""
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
    
    async def add_image_to_vector_db(self, image_path: str, description: str = None) -> bool:
        """将图片添加到向量数据库"""
        vector = await multimodal_embedding_model.embed_image(image_path=image_path)
        if vector is None:
            return False
        
        if description is None:
            image_understanding = llm_client_manager.get_multimodal_client()
            import base64
            with open(image_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode('utf-8')
            resp = await image_understanding.chat.completions.create(
                model=settings.MULTIMODAL_MODEL,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "请用中文简要描述这张图片的内容，用于教学资料检索，控制在50字以内。"},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                    ]
                }],
                max_tokens=100
            )
            description = resp.choices[0].message.content
        
        return await qdrant_manager.add_multimodal_document(
            content=description,
            vector=vector,
            content_type="image",
            image_path=image_path,
            metadata={"source": "upload", "description": description}
        )
    
    async def execute_text_only(self, query: str) -> Dict[str, Any]:
        """纯文本RAG执行"""
        contexts = await self.retrieve_text(query)
        context_text = "\n".join([c["content"] for c in contexts])
        response = await self.generate(query, context_text)
        reflection = await self.reflect(query, response, context_text)
        
        if reflection.get("needs_retrieval"):
            contexts = await self.retrieve_text(query, top_k=10)
            context_text = "\n".join([c["content"] for c in contexts])
            response = await self.generate(query, context_text)
        
        return {"response": response, "contexts": contexts, "reflection": reflection}
    
    async def execute_multimodal(self, query: str) -> Dict[str, Any]:
        """多模态RAG执行 - 同时检索文本和图片"""
        results = await self.retrieve_multimodal(query)
        
        text_contexts = results.get("text_results", [])
        image_contexts = results.get("image_results", [])
        
        context_text = "\n".join([c["content"] for c in text_contexts])
        image_descriptions = [c["content"] for c in image_contexts]
        
        response = await self.generate(query, context_text, image_descriptions if image_descriptions else None)
        reflection = await self.reflect(query, response, context_text)
        
        return {
            "response": response, 
            "text_contexts": text_contexts, 
            "image_contexts": image_contexts,
            "reflection": reflection
        }


multimodal_self_rag = MultimodalSelfRAG()
