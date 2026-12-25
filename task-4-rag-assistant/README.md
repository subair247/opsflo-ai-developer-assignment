# Task 4 — Retrieval-Based AI Assistant (RAG Basics)

## Overview
A Python CLI Retrieval-Augmented Generation (RAG) assistant that answers industrial maintenance questions grounded strictly in a local knowledge base of maintenance documents. It displays and logs the exact document chunks, source filenames, and ChromaDB similarity distance scores used to produce every answer.

This task fulfills **Group 2 — Task 4** of the OpsFlo AI Developer Intern Technical Assessment.

## Architecture Diagram

```mermaid
flowchart TB
    subgraph S1["Stage 1: Document Ingestion (Runs Once When Index Is Empty)"]
        A["documents/*.txt<br/>(3 Maintenance Files)"] --> B["document_loader.py<br/>(Load Text + Metadata)"]
        B --> C["chunking.py<br/>(500 chars, 50 overlap)"]
        C --> D["embeddings.py<br/>(all-MiniLM-L6-v2)"]
        D --> E[("vector_db/<br/>ChromaDB: maintenance_documents")]
    end

    subgraph S2["Stage 2: Question Answering (Per User Query)"]
        Q["User Question<br/>(Terminal CLI)"] --> E2["embeddings.py<br/>(Same Embedding Model)"]
        E2 --> R["retriever.py<br/>(Top-K Search, k=3)"]
        E --> R
        R --> L["llm_handler.py<br/>(Groq LLM, Context-Only Prompt)"]
        L --> O["Grounded Answer +<br/>Displayed Chunks"]
        R --> LOG["logs/retrieval_logs.json<br/>(Query, Chunks, Scores, Answer)"]
        O --> LOG
    end

    classDef doc fill:#1e3a5f,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
    classDef core fill:#1e293b,stroke:#64748b,stroke-width:2px,color:#ffffff;
    classDef llm fill:#312e81,stroke:#818cf8,stroke-width:2px,color:#ffffff;
    classDef data fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ffffff;

    class A,Q,O doc;
    class B,C,R core;
    class D,E2,L llm;
    class E,LOG data;
```

## Key Features
- **Multi-Document Knowledge Base:** Loads 3 separate maintenance `.txt` files (`maintenance_manual.txt`, `machine_safety.txt`, `troubleshooting.txt`) with preserved metadata.
- **Overlapping Chunking:** Splits documents into 9 focused chunks with `chunk_size=500` and `chunk_overlap=50`, tagging each chunk with a sequential `chunk_id`.
- **Persistent Vector Storage:** Stores chunks and embeddings locally in ChromaDB (`./vector_db`), reloading the index on future runs without reprocessing documents.
- **Top-K Scored Retrieval:** Returns the top `k=3` most relevant chunks along with source filenames and L2 distance scores.
- **Strictly Grounded Responses:** Instructs the Groq LLM (`temperature=0`) to answer only from retrieved context and refuse unsupported questions.
- **Full Audit Logging:** Displays retrieved chunks in the terminal and logs every query, chunk, source file, distance score, timestamp, and answer to `logs/retrieval_logs.json`.

## Tech Stack
| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core application development |
| **Framework** | LangChain (`langchain`, `langchain-community`, `langchain-text-splitters`) | Document objects, splitting, and orchestration |
| **Embedding Model** | `sentence-transformers/all-MiniLM-L6-v2` (`langchain-huggingface`) | Local CPU embeddings (no API key needed) |
| **Vector Database** | ChromaDB (`langchain-chroma`, `chromadb`) | Local persistent vector storage and similarity search |
| **LLM Provider & Model** | Groq API (`langchain-groq`, `openai/gpt-oss-20b`) | Grounded natural-language answer generation |
| **Config Management** | `python-dotenv` | Loads `LLM_API_KEY` and `LLM_MODEL` from `.env` |

## Project Structure
```text
task-4-rag-assistant/
├── main.py                # Entry point; connects ingestion, QA, display & logging
├── document_loader.py     # Loads .txt files from documents/ with metadata
├── chunking.py            # RecursiveCharacterTextSplitter (500 / 50)
├── embeddings.py          # Initializes all-MiniLM-L6-v2 embedding model
├── vector_store.py        # Manages persistent ChromaDB collection
├── retriever.py           # Top-K similarity search with distance scores
├── llm_handler.py         # Grounded system prompt + Groq LLM generation
├── documents/
│   ├── maintenance_manual.txt
│   ├── machine_safety.txt
│   └── troubleshooting.txt
├── vector_db/             # Local ChromaDB persistence (created on first run)
├── logs/
│   └── retrieval_logs.json # Saved log of queries, chunks, scores & answers
├── requirements.txt       # Task 4 dependencies
├── .env                   # Local only (API key & model; ignored by Git)
└── README.md
```

## How This RAG System Works

### 1. What Is RAG?
Retrieval-Augmented Generation (RAG) combines semantic search with an LLM. Instead of relying on an LLM's memorized training data, the system retrieves relevant excerpts from an external knowledge base first and passes them to the LLM as the only source of truth.

### 2. Why `all-MiniLM-L6-v2` Was Selected
Groq provides fast LLM inference but does not offer embedding models. `sentence-transformers/all-MiniLM-L6-v2` runs locally on CPU, requires no API key or extra cost, normalizes embeddings for consistent scoring, and is shared by both indexing and querying so documents and questions live in the same vector space.

### 3. Why ChromaDB Was Selected
ChromaDB runs locally with zero external server setup, supports persistent storage directly inside `./vector_db`, preserves chunk metadata (`document_name`, `document_type`, `source_path`, `chunk_id`), and integrates natively with LangChain.

### 4. How Chunking Works (`chunking.py`)
`RecursiveCharacterTextSplitter` splits text using `chunk_size=500` characters and `chunk_overlap=50` characters. Smaller chunks keep retrieved context focused on specific instructions (such as inspection steps or vibration causes), while the 50-character overlap preserves context across boundaries.

### 5. How Retrieval Works (`retriever.py`)
Queries are embedded with the same `all-MiniLM-L6-v2` model and matched against ChromaDB using `similarity_search_with_score(query, k=3)`. In ChromaDB's default L2 distance metric, a **lower `distance_score`** indicates higher semantic similarity.

### 6. How the LLM Uses Retrieved Context (`llm_handler.py`)
The top 3 chunks are labeled with their source filenames (`[Chunk 1 - maintenance_manual.txt]`) and placed into the `{context}` block of the prompt. With `temperature=0`, the Groq LLM synthesizes a concise answer strictly from those excerpts.

### 7. How Unsupported Questions Are Handled
The system prompt explicitly forbids outside knowledge and instructs the model to reply:
> `"Sufficient information is not available in the provided maintenance documents."`

This behavior is verified with both out-of-scope maintenance questions (*sensor calibration*) and unrelated trivia (*Who invented the telephone?*).

### 8. How Retrieved Chunks Are Logged (`main.py`)
Every run appends a structured JSON entry to `logs/retrieval_logs.json` containing:
- `timestamp` (UTC ISO format)
- `user_query`
- `retrieved_chunks` (`chunk_id`, `source_document`, `source_path`, `distance_score`, `content`)
- `generated_response`

## Issues Faced & How They Were Solved
- **No Embedding Endpoint on Groq:** Because Groq only serves LLM generation models and not embeddings, Task 4 could not use Groq for vectorizing chunks.  
  **Solution:** Paired Groq (`langchain-groq`) for answer generation with a local Hugging Face embedding model (`sentence-transformers/all-MiniLM-L6-v2`) via `langchain-huggingface`, matching the Reference Material recommendation (page 34).
- **Empty Initial Log File:** Pre-creating an empty `logs/retrieval_logs.json` would trigger a `JSONDecodeError` when calling `json.loads()`.  
  **Solution:** Added a whitespace check in `append_retrieval_log()` to initialize an empty list when the file has no content yet.

## Setup & Installation
1. Activate the virtual environment from the repository root:
   ```powershell
   venv\Scripts\activate
   ```
2. Move into the Task 4 folder and install dependencies:
   ```powershell
   cd task-4-rag-assistant
   pip install -r requirements.txt
   ```
3. Add your Groq API key to `task-4-rag-assistant/.env` (never commit this file):
   ```text
   LLM_API_KEY=your_groq_api_key_here
   LLM_MODEL=openai/gpt-oss-20b
   ```

## How to Run & Test
```powershell
python main.py
```

On the first run, the app downloads `all-MiniLM-L6-v2`, indexes **9 chunks from 3 documents** into `vector_db/`, and prints:
`Indexed 9 chunks from 3 documents into ChromaDB.`

On subsequent runs, it skips reprocessing and prints:
`Loaded existing ChromaDB vector index.`

## Verified Test Results (8 Queries)

| # | User Question | Top Source Chunk | Top Distance Score | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | How do I inspect a conveyor belt? | `maintenance_manual.txt` | `0.5029` | Grounded daily/weekly/monthly/quarterly steps |
| 2 | What causes unusual vibration in the conveyor belt? | `troubleshooting.txt` | `0.3942` | Listed all 4 documented vibration causes |
| 3 | How frequently should components be inspected? | `maintenance_manual.txt` | `0.8239` | Returned full inspection schedule |
| 4 | What should I do before performing repairs? | `machine_safety.txt` | `0.8869` | Listed all 5 safety & LOTO procedures |
| 5 | What should I do if the conveyor belt is slipping? | `maintenance_manual.txt` + `troubleshooting.txt` | `0.6376` | Returned belt slipping troubleshooting steps |
| 6 | What PPE is required during maintenance? | `machine_safety.txt` | `1.0754` | Gloves, safety glasses, and safety boots |
| 7 | What is the recommended procedure for sensor calibration? | `maintenance_manual.txt` | `1.4359` | Refused — sufficient info not available |
| 8 | Who invented the telephone? | `machine_safety.txt` | `1.7282` | Refused — sufficient info not available |

*(Full retrieved chunks, scores, and generated responses are logged in `logs/retrieval_logs.json`.)*

## Limitations & Production Improvements
- **Limitations:**
  - Small local knowledge base (3 `.txt` files) with no PDF/DOCX ingestion pipeline yet.
  - Uses basic L2 similarity retrieval without a distance cutoff threshold or reranker (so even unrelated queries still send 3 chunks to the LLM).
  - No automated retrieval/faithfulness evaluation metrics.
- **Production Improvements:**
  - Add a **similarity threshold** to skip LLM calls when retrieved chunks are clearly irrelevant.
  - Add hybrid search (BM25 + dense vectors) and a cross-encoder reranker for higher precision.
  - Implement document versioning, metadata filtering (by machine/model), and an automated evaluation framework (e.g., RAGAS) for faithfulness and recall.
  - Support PDF/HTML manuals and incremental re-indexing when documents change.