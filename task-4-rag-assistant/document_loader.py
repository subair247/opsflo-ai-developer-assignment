from pathlib import Path
from langchain_core.documents import Document

DOCUMENTS_DIR = Path(__file__).resolve().parent / "documents"

def load_documents(documents_dir: Path = DOCUMENTS_DIR) -> list[Document]:
    """Load all .txt maintenance documents and attach source metadata."""
    if not documents_dir.exists():
        raise FileNotFoundError(f"Documents directory not found: {documents_dir}")

    txt_files = sorted(documents_dir.glob("*.txt"))
    if not txt_files:
        raise ValueError(f"No .txt files found in: {documents_dir}")

    documents: list[Document] = []

    for file_path in txt_files:
        content = file_path.read_text(encoding="utf-8").strip()
        if not content:
            continue

        doc = Document(
            page_content=content,
            metadata={
                "document_name": file_path.name,
                "document_type": "txt",
                "source_path": str(file_path.relative_to(documents_dir.parent)),
            },
        )
        documents.append(doc)

    return documents