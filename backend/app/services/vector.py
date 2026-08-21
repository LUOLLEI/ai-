"""ChromaDB 向量服务：错题向量化 + 相似检索，用于答疑上下文召回。"""
import hashlib
from typing import Optional

from ..config import CHROMA_DIR, ERROR_COLLECTION

try:
    import chromadb

    _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    _collection = _client.get_or_create_collection(
        name=ERROR_COLLECTION, metadata={"hnsw:space": "cosine"}
    )
    AVAILABLE = True
except Exception:  # pragma: no cover - 环境无 chromadb 时降级
    _collection = None
    AVAILABLE = False


class VectorService:
    """错题向量存储与检索。不可用时静默降级（不影响主流程）。"""

    def __init__(self) -> None:
        self.available = AVAILABLE
        self._col = _collection

    @staticmethod
    def _embed(text: str) -> list[float]:
        """轻量 hash 嵌入（演示用）。接入真实 embedding 模型时替换此函数。"""
        n = 384
        vec = [0.0] * n
        for token in text.lower().split() + list(text.replace(" ", ""))[:256]:
            h = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16)
            vec[h % n] += 1.0
        norm = sum(v * v for v in vec) ** 0.5 or 1.0
        return [v / norm for v in vec]

    def add_error(self, error_id: int, text: str, metadata: dict) -> bool:
        if not self.available:
            return False
        try:
            self._col.add(
                ids=[str(error_id)],
                embeddings=[self._embed(text)],
                metadatas=[metadata],
            )
            return True
        except Exception:
            return False

    def update_error(self, error_id: int, text: str, metadata: dict) -> bool:
        self.delete_error(error_id)
        return self.add_error(error_id, text, metadata)

    def delete_error(self, error_id: int) -> bool:
        if not self.available:
            return False
        try:
            self._col.delete(ids=[str(error_id)])
            return True
        except Exception:
            return False

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """返回最相似的错题 [{id, subject, knowledge_point, question, distance}]。"""
        if not self.available:
            return []
        try:
            res = self._col.query(
                query_embeddings=[self._embed(query)], n_results=min(top_k, 10)
            )
        except Exception:
            return []
        out: list[dict] = []
        ids = res.get("ids", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]
        for i, eid in enumerate(ids):
            m = metas[i] or {}
            out.append(
                {
                    "id": eid,
                    "subject": m.get("subject", ""),
                    "knowledge_point": m.get("knowledge_point", ""),
                    "question": m.get("question", ""),
                    "distance": round(float(dists[i]), 4) if dists else 0.0,
                }
            )
        return out


vector_service = VectorService()
