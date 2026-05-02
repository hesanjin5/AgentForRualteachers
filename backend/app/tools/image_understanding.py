"""图片理解工具 - 多模态LLM"""
from typing import Any, Dict
from app.tools.base import BaseTool
from app.config import settings
from app.llm_client import llm_client_manager
import base64


class ImageUnderstandingTool(BaseTool):
    name = "image_understanding"
    description = "使用多模态LLM理解图片内容"
    
    async def execute(self, image_path: str = None, image_base64: str = None, prompt: str = "请描述这张图片") -> Dict[str, Any]:
        """使用多模态LLM理解图片"""
        try:
            client = llm_client_manager.get_multimodal_client()
            
            if image_path:
                with open(image_path, "rb") as f:
                    image_base64 = base64.b64encode(f.read()).decode('utf-8')
            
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
                max_tokens=1000
            )
            
            return {"success": True, "description": response.choices[0].message.content}
        except Exception as e:
            return {"success": False, "error": str(e)}
