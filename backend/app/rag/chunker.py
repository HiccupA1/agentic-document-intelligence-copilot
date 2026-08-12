from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    document: str
    text: str


def chunk_text(document: str, text: str, chunk_size: int = 700, overlap: int = 120) -> list[DocumentChunk]:
    clean_text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if not clean_text:
        return []

    chunks: list[DocumentChunk] = []
    start = 0
    index = 1
    while start < len(clean_text):
        end = min(start + chunk_size, len(clean_text))
        chunk = clean_text[start:end].strip()
        if chunk:
            chunks.append(DocumentChunk(chunk_id=f"{document}:chunk_{index}", document=document, text=chunk))
            index += 1
        if end == len(clean_text):
            break
        start = max(end - overlap, start + 1)
    return chunks
