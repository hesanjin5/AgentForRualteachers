from typing import List, Optional, Union
import base64
from app.config import settings
from app.llm_client import llm_client_manager


class MultimodalEmbeddingModel:
    def __init__(self):
        self.text_model_name = settings.EMBEDDING_MODEL
        self.multimodal_model_name = settings.MULTIMODAL_EMBEDDING_MODEL
    
    async def embed_text(self, text: str) -> List[float]:
        """将文本转换为向量"""
        client = llm_client_manager.get_default_client()
        response = await client.embeddings.create(
            model=self.text_model_name,
            input=text
        )
        return response.data[0].embedding
    
    async def embed_image(self, image_path: str = None, image_base64: str = None) -> Optional[List[float]]:
        """将图片转换为向量
        
        如果支持多模态embedding模型，使用多模态模型
        否则使用多模态LLM生成图片描述，再将描述转为向量
        """
        try:
            if image_path:
                with open(image_path, "rb") as f:
                    image_base64 = base64.b64encode(f.read()).decode('utf-8')
            
            client = llm_client_manager.get_multimodal_client()
            
            prompt = "请用简洁的中文描述这张图片的主要内容、关键元素和视觉特征，控制在50字以内。"
            response = await client.chat.completions.create(
                model=settings.MULTIMODAL_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
                            }
                        ]
                    }
                ],
                max_tokens=100
            )
            
            description = response.choices[0].message.content
            
            text_vector = await self.embed_text(description)
            
            return text_vector
        except Exception as e:
            print(f"图片embedding失败: {str(e)}")
            return None
    
    async def embed(self, text: str) -> List[float]:
        """兼容旧接口的文本embedding方法"""
        return await self.embed_text(text)


multimodal_embedding_model = MultimodalEmbeddingModel()
