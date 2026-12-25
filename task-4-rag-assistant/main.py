from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from chunking import chunk_documents
from document_loader import load_documents
from embeddings import get_embedding_model
from llm_handler import generate_answer
from retriever import retrieve_relevant_chunks
from vector_store import load_or_build_vector_store

LOG_FILE = Path(__file__).resolve().parent / "logs" / "retrieval_logs.json"

def append_retrieval_log(
    query: str,
    retrieved_chunks: list[dict[str, Any]],
    generated_response: str,
) -> None:
    """Append the query, retrieved chunks, and answer to logs/retrieval_logs.json."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    logs: list[dict[str, Any]] = []
    if LOG_FILE.exists():
        raw_text = LOG_FILE.read_text(encoding="utf-8").strip()
        if raw_text:
            logs = json.loads(raw_text)

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_query": query,
        "retrieved_chunks": retrieved_chunks,
        "generated_response": generated_response,
    }
    logs.append(entry)

    LOG_FILE.write_text(json.dumps(logs, indent=4), encoding="utf-8")

def display_results(
    query: str,
    retrieved_chunks: list[dict[str, Any]],
    answer: str,
) -> None:
    """Print the query, retrieved document chunks, and grounded answer."""
    print("\n--- User Question ---")
    print(query)

    print("\n--- Retrieved Chunks ---")
    for index, chunk in enumerate(retrieved_chunks, start=1):
        source = chunk["source_document"]
        score = chunk["distance_score"]
        print(f"\nChunk {index} - {source} (distance_score: {score})")
        print(chunk["content"])

    print("\n--- Generated Answer ---")
    print(answer)

def main() -> None:
    """CLI entry point for the Retrieval-Based AI Assistant (RAG)."""
    print("=== OpsFlo Maintenance RAG Assistant ===")

    try:
        embedding_model = get_embedding_model()
        documents = load_documents()
        chunks = chunk_documents(documents)
        vector_store, was_built = load_or_build_vector_store(chunks, embedding_model)

        if was_built:
            print(
                f"Indexed {len(chunks)} chunks from {len(documents)} documents into ChromaDB."
            )
        else:
            print("Loaded existing ChromaDB vector index.")

        query = input("\nEnter your maintenance question: ").strip()
        if not query:
            raise ValueError("Question cannot be empty.")

        retrieved_chunks = retrieve_relevant_chunks(vector_store, query, k=3)
        answer = generate_answer(query, retrieved_chunks)

        display_results(query, retrieved_chunks, answer)
        append_retrieval_log(query, retrieved_chunks, answer)
        print(f"\nLogged to {LOG_FILE.relative_to(LOG_FILE.parent.parent)}")

    except ValueError as exc:
        print(f"\nInput/Config Error: {exc}")
    except FileNotFoundError as exc:
        print(f"\nFile Error: {exc}")
    except Exception as exc:
        print(f"\nUnexpected Error: {exc}")

if __name__ == "__main__":
    main()