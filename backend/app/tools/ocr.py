"""OCR工具"""
from typing import Any, Dict
from app.tools.base import BaseTool
import base64


class OCRTool(BaseTool):
    name = "ocr"
    description = "从图片中提取文字（OCR）"
    
    async def execute(self, image_path: str = None, image_base64: str = None) -> Dict[str, Any]:
        """从图片中提取文字"""
        try:
            import pytesseract
            from PIL import Image
            
            if image_path:
                image = Image.open(image_path)
                text = pytesseract.image_to_string(image, lang='chi_sim+eng')
                return {"success": True, "text": text}
            elif image_base64:
                image_data = base64.b64decode(image_base64)
                from io import BytesIO
                image = Image.open(BytesIO(image_data))
                text = pytesseract.image_to_string(image, lang='chi_sim+eng')
                return {"success": True, "text": text}
            else:
                return {"success": False, "error": "需要提供image_path或image_base64"}
        except Exception as e:
            return {"success": False, "error": str(e)}
