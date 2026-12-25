from pathlib import Path
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

VECTOR_DB_DIR = Path(__file__).resolve().parent / "vector_db"
COLLECTION_NAME = "maintenance_documents"

def get_vector_store(embedding_model: Embeddings) -> Chroma:
    """Connect to the persisted ChromaDB collection."""
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(VECTOR_DB_DIR),
    )

def build_vector_store(
    chunks: list[Document],
    embedding_model: Embeddings,
) -> Chroma:
    """Create or replace the ChromaDB collection with newly chunked documents."""
    vector_store = get_vector_store(embedding_model)

    existing_ids = vector_store.get()["ids"]
    if existing_ids:
        vector_store.delete(ids=existing_ids)

    vector_store.add_documents(chunks)
    return vector_store

def load_or_build_vector_store(
    chunks: list[Document],
    embedding_model: Embeddings,
) -> tuple[Chroma, bool]:
    """Load existing persisted vectors, or index chunks if the DB is empty.

    Returns (vector_store, was_built).
    """
    vector_store = get_vector_store(embedding_model)
    existing_count = len(vector_store.get()["ids"])

    if existing_count > 0:
        return vector_store, False

    vector_store.add_documents(chunks)
    return vector_store, True