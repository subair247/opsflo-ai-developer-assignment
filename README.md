# OpsFlo AI Developer Intern — Technical Assessment

## Overview
This repository contains my complete implementation of the **OpsFlo AI Developer Intern Technical Assessment**. Following the mandatory selection rule (one task from Group 1 and one task from Group 2), I implemented:

- **Group 1 — Task 1:** [Intelligent Maintenance Agent (Agentic AI + SQL)](./task-1-maintenance-agent/README.md)
- **Group 2 — Task 4:** [Retrieval-Based AI Assistant (RAG Basics)](./task-4-rag-assistant/README.md)

Both applications are built as clean, modular Python CLI tools with strict schema validation, persistent local storage, comprehensive logging, and verified sample outputs.

## Architecture Overview

### Task 1: Intelligent Maintenance Agent (Agentic AI + SQL)

```mermaid
flowchart LR
    U1["Maintenance Complaint<br/>(CLI Input)"] --> C1["Groq LLM Classifier<br/>(Category + Priority)"]
    C1 --> V1["Pydantic Validation<br/>(JSON Schema)"]
    V1 --> D1[("SQLite DB<br/>maintenance.db")]

    classDef user fill:#1e3a5f,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
    classDef ai fill:#312e81,stroke:#818cf8,stroke-width:2px,color:#ffffff;
    classDef store fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ffffff;

    class U1 user;
    class C1,V1 ai;
    class D1 store;
```

### Task 4: Retrieval-Based AI Assistant (RAG Basics)

```mermaid
flowchart LR
    DOC["3 Maintenance .txt Docs"] --> CH["Chunking (500 / 50)<br/>+ all-MiniLM-L6-v2"]
    CH --> VS[("ChromaDB<br/>vector_db/")]
    U4["Maintenance Question<br/>(CLI Input)"] --> RET["Top-K Retrieval<br/>(k=3 + Scores)"]
    VS --> RET
    RET --> LLM4["Groq LLM<br/>(Context-Only Answer)"]
    LLM4 --> LOG4["retrieval_logs.json"]

    classDef user fill:#1e3a5f,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
    classDef ai fill:#312e81,stroke:#818cf8,stroke-width:2px,color:#ffffff;
    classDef store fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ffffff;

    class DOC,U4 user;
    class CH,RET,LLM4 ai;
    class VS,LOG4 store;
```

## Selected Tasks & Key Features

| Task | Description | Key Capabilities |
| :--- | :--- | :--- |
| **[Task 1 — Intelligent Maintenance Agent](./task-1-maintenance-agent/README.md)** | Classifies natural language maintenance complaints and stores them in SQL | 4 categories (`Electrical`, `Mechanical`, `Sensor`, `Unknown`), 3 priorities (`Low`, `Medium`, `High`), Pydantic JSON validation, SQLite persistence |
| **[Task 4 — Retrieval-Based AI Assistant (RAG)](./task-4-rag-assistant/README.md)** | Answers maintenance queries strictly from local documents | Multi-file ingestion, `RecursiveCharacterTextSplitter` (500/50), local `all-MiniLM-L6-v2` embeddings, persistent ChromaDB, grounded Groq responses, full retrieval logging |

## Technologies Used
- **Language:** Python 3.10+
- **Orchestration:** LangChain (`langchain`, `langchain-community`, `langchain-text-splitters`)
- **LLM API:** Groq (`langchain-groq`, default model: `openai/gpt-oss-20b`)
- **Embeddings (Task 4):** Hugging Face local `sentence-transformers/all-MiniLM-L6-v2` (`langchain-huggingface`)
- **Validation (Task 1):** Pydantic
- **Storage:** SQLite (`sqlite3`, Task 1) & ChromaDB (`langchain-chroma`, Task 4)
- **Environment & Utilities:** `python-dotenv`, `numpy`, `pandas`

## Project Folder Structure
```text
opsflo-ai-developer-assignment/
│
├── task-1-maintenance-agent/
│   ├── main.py
│   ├── classifier.py
│   ├── database.py
│   ├── prompt.py
│   ├── models.py
│   ├── requirements.txt
│   ├── database/
│   │   └── maintenance.db
│   ├── sample_inputs/
│   │   └── sample_inputs.txt
│   ├── sample_outputs/
│   │   └── sample_output.json
│   └── README.md
│
├── task-4-rag-assistant/
│   ├── main.py
│   ├── document_loader.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── llm_handler.py
│   ├── documents/
│   │   ├── maintenance_manual.txt
│   │   ├── machine_safety.txt
│   │   └── troubleshooting.txt
│   ├── vector_db/
│   ├── logs/
│   │   └── retrieval_logs.json
│   ├── requirements.txt
│   └── README.md
│
├── documentation/
│   ├── assumptions.md
│   ├── tradeoffs.md
│   ├── production_improvements.md
│   └── architecture.md
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Prerequisites
- Python 3.10 or higher
- Git
- A free [Groq API key](https://console.groq.com/)

## Installation
1. Clone the repository:
   ```powershell
   git clone <https://github.com/subair247/opsflo-ai-developer-assignment.git>
   cd opsflo-ai-developer-assignment
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
   *(On macOS/Linux: `source .venv/bin/activate`)*
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Environment Configuration
Create a `.env` file inside **both** `task-1-maintenance-agent/` and `task-4-rag-assistant/` (these files are gitignored and never pushed to GitHub):

```text
LLM_API_KEY=your_groq_api_key_here
LLM_MODEL=openai/gpt-oss-20b
```

## How to Run

### Task 1 — Intelligent Maintenance Agent
```powershell
cd task-1-maintenance-agent
python main.py
```

### Task 4 — Retrieval-Based AI Assistant (RAG)
```powershell
cd task-4-rag-assistant
python main.py
```

*(See each task's individual `README.md` for full architecture details and walkthroughs.)*

## Sample Inputs & Outputs
- **Task 1:**
  - Input: `"Motor wiring is damaged"` → Output: `{"complaint": "Motor wiring is damaged", "category": "Electrical", "priority": "High"}` (saved to SQLite)
  - Full examples: [`task-1-maintenance-agent/sample_inputs/`](./task-1-maintenance-agent/sample_inputs/) and [`task-1-maintenance-agent/sample_outputs/sample_output.json`](./task-1-maintenance-agent/sample_outputs/sample_output.json)
- **Task 4:**
  - Supported query: `"What causes unusual vibration in the conveyor belt?"` → Retrieves `troubleshooting.txt` (`distance_score: 0.3942`) and lists all 4 documented causes.
  - Unsupported query: `"Who invented the telephone?"` → Refuses with `"Sufficient information is not available in the provided maintenance documents."`
  - Full logs (8 verified queries): [`task-4-rag-assistant/logs/retrieval_logs.json`](./task-4-rag-assistant/logs/retrieval_logs.json)

## Testing Instructions
- **Task 1:** Run `python main.py` with the 5 complaint scenarios listed in [`task-1-maintenance-agent/README.md`](./task-1-maintenance-agent/README.md) (covering Electrical, Mechanical, Sensor, overheating downtime, and ambiguous complaints) and verify each row persists in `database/maintenance.db`.
- **Task 4:** Run `python main.py` with the 8 test questions listed in [`task-4-rag-assistant/README.md`](./task-4-rag-assistant/README.md) (6 in-scope + 2 out-of-scope) and inspect `logs/retrieval_logs.json`.

## Documentation
Detailed engineering notes covering only the two selected tasks are available inside [`documentation/`](./documentation/):
- [`assumptions.md`](./documentation/assumptions.md) — Core assumptions made for Task 1 and Task 4
- [`tradeoffs.md`](./documentation/tradeoffs.md) — Key technology choices and alternatives considered
- [`production_improvements.md`](./documentation/production_improvements.md) — Upgrades required for real-world deployment
- [`architecture.md`](./documentation/architecture.md) — System architecture diagrams for both tasks