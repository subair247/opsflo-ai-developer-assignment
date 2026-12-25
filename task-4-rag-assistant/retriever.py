from typing import Any
from langchain_chroma import Chroma

DEFAULT_TOP_K = 3

def retrieve_relevant_chunks(
    vector_store: Chroma,
    query: str,
    k: int = DEFAULT_TOP_K,
) -> list[dict[str, Any]]:
    """Retrieve the top-k most relevant chunks and their ChromaDB distance scores."""
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Query cannot be empty.")

    results = vector_store.similarity_search_with_score(cleaned_query, k=k)

    retrieved_chunks: list[dict[str, Any]] = []
    for doc, score in results:
        retrieved_chunks.append(
            {
                "chunk_id": doc.metadata.get("chunk_id"),
                "source_document": doc.metadata.get("document_name", "unknown"),
                "source_path": doc.metadata.get("source_path", "unknown"),
                "distance_score": round(float(score), 4),
                "content": doc.page_content,
            }
        )

    return retrieved_chunks