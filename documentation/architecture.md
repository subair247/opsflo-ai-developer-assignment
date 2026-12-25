# System Architecture

This document outlines the implemented architecture for **Task 1** and **Task 4**.

## Task 1: Intelligent Maintenance Agent (Agentic AI + SQL)

```mermaid
flowchart LR
    A["User Complaint<br/>(Terminal CLI)"] --> B["main.py<br/>(Workflow Controller)"]
    B --> C["classifier.py<br/>(Groq LLM: openai/gpt-oss-20b)"]
    P["prompt.py<br/>(Category & Priority Rules)"] --> C
    C --> D["models.py<br/>(Pydantic Validation)"]
    D --> E["Structured JSON Output<br/>(complaint, category, priority)"]
    E --> F["database.py<br/>(Parameterized SQLite Insert)"]
    F --> G[("database/maintenance.db<br/>(maintenance_complaints)")]
```

**Flow Summary:**
1. `main.py` initializes SQLite and reads the natural-language complaint.
2. `classifier.py` sends the complaint with `prompt.py` instructions to Groq (`temperature=0`).
3. `models.py` enforces allowed categories (`Electrical`, `Mechanical`, `Sensor`, `Unknown`) and priorities (`Low`, `Medium`, `High`).
4. `database.py` persists the validated record into `maintenance_complaints` with an automatic timestamp.

---

## Task 4: Retrieval-Based AI Assistant (RAG Basics)

```mermaid
flowchart LR
    DOC["3 Maintenance .txt Docs"] --> LOAD["document_loader.py<br/>(Text + Metadata)"]
    LOAD --> CHUNK["chunking.py<br/>(500 chars / 50 overlap)"]
    CHUNK --> EMB1["embeddings.py<br/>(all-MiniLM-L6-v2)"]
    EMB1 --> VS[("vector_store.py<br/>ChromaDB: vector_db/")]

    Q["User Question<br/>(Terminal CLI)"] --> EMB2["embeddings.py<br/>(Same Model)"]
    EMB2 --> RET["retriever.py<br/>(Top-K Search, k=3 + Scores)"]
    VS --> RET
    RET --> LLM["llm_handler.py<br/>(Groq LLM, Context-Only)"]
    LLM --> OUT["Grounded Answer +<br/>Displayed Chunks"]
    RET --> LOG["logs/retrieval_logs.json"]
    OUT --> LOG
```

**Flow Summary:**
1. **Stage 1 (Ingestion):** Loads 3 `.txt` files with metadata, splits them into 9 overlapping chunks, embeds them with `all-MiniLM-L6-v2`, and persists them to ChromaDB (`maintenance_documents`). Subsequent runs reuse the stored index without re-embedding.
2. **Stage 2 (Question Answering):** Embeds the user's question with the same model, retrieves the top `k=3` chunks and L2 distance scores, prompts Groq to answer strictly from that context (or refuse if unsupported), prints the chunks + answer, and logs the full record to `logs/retrieval_logs.json`.