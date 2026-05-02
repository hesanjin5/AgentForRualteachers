"""Qdrant向量数据库客户端"""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.config import settings
from typing import List, Dict, Any, Optional
import uuid


class QdrantManager:
    def __init__(self):
        self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = settings.QDRANT_COLLECTION
    
    async def init_collection(self, vector_size: int = 768):
        collections = [c.name for c in self.client.get_collections().collections]
        if self.collection_name not in collections:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )
    
    async def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        points = []
        for doc in documents:
            points.append(PointStruct(
                id=str(uuid.uuid4()),
                vector=doc["vector"],
                payload={
                    "content": doc["content"],
                    "metadata": doc.get("metadata", {}),
                    "level": doc.get("level", "paragraph"),
                    "doc_id": doc.get("doc_id"),
                    "content_type": doc.get("content_type", "text"),
                    "image_path": doc.get("image_path", ""),
                }
            ))
        self.client.upsert(collection_name=self.collection_name, points=points)
        return True
    
    async def add_multimodal_document(self, content: str, vector: List[float], content_type: str = "text", 
                                     image_path: str = "", metadata: Dict[str, Any] = None) -> bool:
        """添加多模态文档（文本或图片描述）"""
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "content": content,
                "metadata": metadata or {},
                "level": "document",
                "doc_id": f"{content_type}_{uuid.uuid4().hex[:8]}",
                "content_type": content_type,
                "image_path": image_path,
            }
        )
        self.client.upsert(collection_name=self.collection_name, points=[point])
        return True
    
    async def search(self, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
        )
        return [{"content": r.payload["content"], "metadata": r.payload["metadata"], "score": r.score,
                 "content_type": r.payload.get("content_type", "text"),
                 "image_path": r.payload.get("image_path", "")} for r in results]
    
    async def search_by_type(self, query_vector: List[float], content_type: str = "text", limit: int = 5) -> List[Dict[str, Any]]:
        """按内容类型搜索（text 或 image）"""
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit * 3,
        )
        filtered = [r for r in results if r.payload.get("content_type") == content_type][:limit]
        return [{"content": r.payload["content"], "metadata": r.payload["metadata"], "score": r.score,
                 "content_type": r.payload.get("content_type", "text"),
                 "image_path": r.payload.get("image_path", "")} for r in filtered]
    
    async def search_hierarchical(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        doc_results = self.client.search(collection_name=self.collection_name, query_vector=query_vector, limit=top_k, filter=None)
        para_results = self.client.search(collection_name=self.collection_name, query_vector=query_vector, limit=top_k * 2)
        filtered = [r for r in para_results if r.payload.get("level") == "paragraph"][:top_k]
        return [{"content": r.payload["content"], "metadata": r.payload["metadata"], "score": r.score,
                 "content_type": r.payload.get("content_type", "text"),
                 "image_path": r.payload.get("image_path", "")} for r in filtered]
    
    async def search_multimodal(self, query_vector: List[float], top_k: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """多模态搜索 - 同时检索文本和图片内容"""
        text_results = await self.search_by_type(query_vector, content_type="text", limit=top_k)
        image_results = await self.search_by_type(query_vector, content_type="image", limit=top_k)
        
        return {
            "text_results": text_results,
            "image_results": image_results,
        }


qdrant_manager = QdrantManager()
