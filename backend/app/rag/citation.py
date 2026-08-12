from typing import Any


def citation_from_chunk(chunk: dict[str, Any]) -> dict[str, Any]:
    return {
        "document": chunk["document"],
        "chunk_id": chunk["chunk_id"],
        "score": chunk.get("score", 0),
    }


def mark_claims_with_sources(claims: list[str], retrieved_chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not retrieved_chunks:
        return [{"claim": claim, "unsupported_by_context": True} for claim in claims]

    primary = citation_from_chunk(retrieved_chunks[0])
    return [
        {
            "claim": claim,
            "source": primary,
            "unsupported_by_context": False,
        }
        for claim in claims
    ]
