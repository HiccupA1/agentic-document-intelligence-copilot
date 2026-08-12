import json
import time
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.rag.embeddings import cosine_similarity, term_frequency
from app.rag.loader import load_documents


class RAGRetriever:
    def __init__(
        self,
        data_dir: str = settings.rag_data_dir,
        index_path: str = settings.rag_index_path,
    ) -> None:
        self.data_dir = str(_resolve_local_path(data_dir))
        self.index_path = _resolve_local_path(index_path)

    def ingest(self) -> dict[str, Any]:
        started = time.perf_counter()
        chunks = load_documents(self.data_dir)
        records = [
            {
                "chunk_id": chunk.chunk_id,
                "document": chunk.document,
                "text": chunk.text,
                "embedding": term_frequency(chunk.text),
            }
            for chunk in chunks
        ]
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(json.dumps({"chunks": records}, indent=2), encoding="utf-8")
        return {
            "documents": len({record["document"] for record in records}),
            "chunks": len(records),
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            "backend": "local_term_frequency",
        }

    def retrieve(self, query: str, limit: int = 5) -> dict[str, Any]:
        started = time.perf_counter()
        if not self.index_path.exists():
            self.ingest()
        if not self.index_path.exists():
            return {"chunks": [], "count": 0, "elapsed_ms": 0, "backend": "local_term_frequency"}

        index = json.loads(self.index_path.read_text(encoding="utf-8"))
        query_vector = term_frequency(query)
        scored = []
        for record in index.get("chunks", []):
            score = cosine_similarity(query_vector, record.get("embedding", {}))
            if score > 0:
                scored.append(
                    {
                        "chunk_id": record["chunk_id"],
                        "document": record["document"],
                        "text": record["text"],
                        "score": round(score, 4),
                    }
                )
        scored.sort(key=lambda item: item["score"], reverse=True)
        selected = scored[: max(1, min(limit, 10))]
        return {
            "chunks": selected,
            "count": len(selected),
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            "backend": "local_term_frequency",
        }


def _resolve_local_path(path: str) -> Path:
    candidate = Path(path)
    if not candidate.is_absolute() and candidate.parts and candidate.parts[0] == "backend" and Path.cwd().name == "backend":
        return Path(*candidate.parts[1:])
    return candidate
