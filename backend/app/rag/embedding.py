from typing import List
from app.config import settings
from app.llm_client import llm_client_manager


class EmbeddingModel:
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
    
    async def embed(self, text: str) -> List[float]:
        client = llm_client_manager.get_default_client()
        response = await client.embeddings.create(model=self.model_name, input=text)
        return response.data[0].embedding


embedding_model = EmbeddingModel()
