from pathlib import Path

from app.rag.chunker import DocumentChunk, chunk_text


SUPPORTED_EXTENSIONS = {".md", ".txt"}


def load_documents(data_dir: str) -> list[DocumentChunk]:
    root = Path(data_dir)
    if not root.exists():
        return []

    chunks: list[DocumentChunk] = []
    for path in sorted(root.rglob("*")):
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        chunks.extend(chunk_text(path.name, text))
    return chunks
