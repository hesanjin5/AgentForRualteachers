from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.config import settings
from typing import List, Dict, Any, Optional
import uuid
import asyncio


class QdrantManager:
    def __init__(self):
        self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = settings.QDRANT_COLLECTION

    def _embed_text(self, text: str):
        try:
            from app.rag.embedding import embedding_model
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    vector = pool.submit(asyncio.run, embedding_model.embed(text)).result()
            else:
                vector = asyncio.run(embedding_model.embed(text))
            return vector
        except Exception as e:
            return [0.0] * 768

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

    async def add_documents_from_file(self, content: str, filename: str, chunk_size: int = 500) -> List[Dict]:
        chunks = []
        lines = content.split("\n")
        current_chunk = ""
        for line in lines:
            if len(current_chunk) + len(line) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = line
            else:
                current_chunk += "\n" + line if current_chunk else line
        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        results = []
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                results.append({"chunk_index": i, "success": False, "error": "empty"})
                continue
            try:
                vector = self._embed_text(chunk)
                if not vector or all(v == 0.0 for v in vector):
                    results.append({"chunk_index": i, "success": False, "error": "embedding_failed"})
                    continue
                await self.add_documents([{
                    "vector": vector,
                    "content": chunk,
                    "metadata": {"filename": filename, "chunk_index": i},
                    "content_type": "text",
                }])
                results.append({"chunk_index": i, "success": True})
            except Exception as e:
                results.append({"chunk_index": i, "success": False, "error": str(e)})
        return results

    async def add_multimodal_document(self, content: str, vector: List[float], content_type: str = "text",
                                     image_path: str = "", metadata: Dict[str, Any] = None) -> bool:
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
        text_results = await self.search_by_type(query_vector, content_type="text", limit=top_k)
        image_results = await self.search_by_type(query_vector, content_type="image", limit=top_k)
        return {"text_results": text_results, "image_results": image_results}

    def health_check(self) -> Dict[str, Any]:
        try:
            collections = [c.name for c in self.client.get_collections().collections]
            exists = self.collection_name in collections
            info = {"status": "connected", "collection_exists": exists, "collection_name": self.collection_name}
            if exists:
                col_info = self.client.get_collection(self.collection_name)
                info["vectors_count"] = col_info.vectors_count
            return info
        except Exception as e:
            return {"status": "error", "error": str(e)}


qdrant_manager = QdrantManager()
