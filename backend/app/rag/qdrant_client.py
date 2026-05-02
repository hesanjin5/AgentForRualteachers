import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.config import settings
from app.rag.embedding import embedding_model
import asyncio


class QdrantManager:
    def __init__(self):
        self.client = None
        self.collection_name = "knowledge_base"

    def _get_client(self):
        if self.client is None:
            host = getattr(settings, 'QDRANT_HOST', 'localhost')
            port = getattr(settings, 'QDRANT_PORT', 6333)
            try:
                self.client = QdrantClient(host=host, port=port)
            except Exception as e:
                print(f"[WARN] Cannot connect to Qdrant at {host}:{port}: {e}")
                self.client = None
        return self.client

    def _ensure_collection(self):
        client = self._get_client()
        if client is None:
            return False
        try:
            collections = client.get_collections().collections
            names = [c.name for c in collections]
            if self.collection_name not in names:
                client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
                )
            return True
        except Exception as e:
            print(f"[WARN] Cannot ensure collection: {e}")
            return False

    def _embed_text(self, text: str):
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    vector = pool.submit(asyncio.run, embedding_model.embed(text)).result()
            else:
                vector = asyncio.run(embedding_model.embed(text))
            return vector
        except Exception as e:
            print(f"[WARN] Embedding failed: {e}")
            return [0.0] * 768

    async def add_document(self, text: str, metadata: dict = None, doc_id: str = None):
        if not self._ensure_collection():
            return False
        try:
            vector = self._embed_text(text)
            client = self._get_client()
            import uuid
            point_id = doc_id or str(uuid.uuid4())
            client.upsert(
                collection_name=self.collection_name,
                points=[PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={"content": text, "metadata": metadata or {}}
                )]
            )
            return True
        except Exception as e:
            print(f"[WARN] Cannot add document: {e}")
            return False

    async def search(self, query: str, top_k: int = 5):
        if not self._ensure_collection():
            return []
        try:
            vector = self._embed_text(query)
            client = self._get_client()
            results = client.search(
                collection_name=self.collection_name,
                query_vector=vector,
                limit=top_k
            )
            return [{"content": r.payload.get("content", ""), "score": r.score, "metadata": r.payload.get("metadata", {})} for r in results]
        except Exception as e:
            print(f"[WARN] Cannot search: {e}")
            return []

    async def add_documents_from_file(self, content: str, filename: str):
        chunks = self._split_text(content, chunk_size=500, overlap=50)
        results = []
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename}_{i}"
            success = await self.add_document(
                text=chunk,
                metadata={"filename": filename, "chunk_index": i},
                doc_id=doc_id
            )
            results.append({"chunk": i, "success": success, "doc_id": doc_id})
        return results

    def _split_text(self, text: str, chunk_size: int = 500, overlap: int = 50):
        if len(text) <= chunk_size:
            return [text]
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap
        return chunks

    def health_check(self):
        client = self._get_client()
        if client is None:
            return {"status": "disconnected"}
        try:
            info = client.get_collection(self.collection_name)
            return {"status": "connected", "vectors_count": info.vectors_count}
        except Exception:
            return {"status": "connected", "collection_exists": False}


qdrant_manager = QdrantManager()
