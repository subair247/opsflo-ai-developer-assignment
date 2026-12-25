# Task 1 — Intelligent Maintenance Agent (Agentic AI + SQL)

## Overview
A Python CLI application that processes natural language industrial equipment maintenance complaints, automatically identifies the issue category and priority using an LLM, validates the output into structured JSON, and stores every record in an SQLite database.

This task fulfills **Group 1 — Task 1** of the OpsFlo AI Developer Intern Technical Assessment.

## Architecture Diagram

```mermaid
flowchart LR
    A["User Input<br/>(Terminal CLI)"] --> B["main.py<br/>(Workflow Controller)"]
    B --> C["classifier.py<br/>(Groq LLM + temperature=0)"]
    P["prompt.py<br/>(Classification & Priority Rules)"] --> C
    C --> D["models.py<br/>(Pydantic Validation)"]
    D --> E["Structured JSON Output<br/>(complaint, category, priority)"]
    E --> F["database.py<br/>(Parameterized SQLite Insert)"]
    F --> G[("database/maintenance.db<br/>(maintenance_complaints)")]
    G --> H["Confirmation & Total Count<br/>(Terminal Output)"]

    classDef input fill:#1e3a5f,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
    classDef core fill:#1e293b,stroke:#64748b,stroke-width:2px,color:#ffffff;
    classDef llm fill:#312e81,stroke:#818cf8,stroke-width:2px,color:#ffffff;
    classDef data fill:#064e3b,stroke:#34d399,stroke-width:2px,color:#ffffff;

    class A,H input;
    class B,P,D,E core;
    class C llm;
    class F,G data;
```

## Key Features
- **Natural Language Input:** Accepts free-text equipment complaints directly from the terminal.
- **LLM Classification (4 Categories):** Classifies complaints into exactly one of `Electrical`, `Mechanical`, `Sensor`, or `Unknown` (choosing `Unknown` for vague inputs instead of guessing).
- **Priority Assignment (3 Levels):** Assigns `Low`, `Medium`, or `High` based on safety risk, equipment downtime, production impact, and fault severity.
- **Strict Schema Validation:** Uses Pydantic `Literal` types and validators so the LLM can never return arbitrary labels or blank entries.
- **Structured JSON Output:** Always outputs formatted JSON containing `complaint`, `category`, and `priority`.
- **SQL Persistence:** Automatically initializes `database/maintenance.db` and inserts validated records safely using parameterized SQLite queries.
- **Error Handling:** Handles missing API keys, empty inputs, schema validation errors, and unexpected runtime failures cleanly without crashing.

## Tech Stack
| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core application development |
| **LLM Integration** | LangChain (`langchain`, `langchain-groq`) | Prompt orchestration and structured LLM output |
| **LLM Provider & Model** | Groq API (`openai/gpt-oss-20b`) | Fast, free-tier natural language classification |
| **Validation** | Pydantic | Strict schema enforcement for category, priority, and text |
| **Database** | SQLite (`sqlite3`, built-in) | Lightweight local SQL storage |
| **Config Management** | `python-dotenv` | Loads `LLM_API_KEY` and `LLM_MODEL` from `.env` |

## Project Structure
```text
task-1-maintenance-agent/
├── main.py                # Entry point; runs the 8-step CLI workflow
├── classifier.py          # Calls Groq LLM and validates structured output
├── prompt.py              # System and user prompt instructions
├── models.py              # Pydantic schemas for allowed categories & priorities
├── database.py            # SQLite setup, insert, and verification queries
├── requirements.txt       # Task 1 dependencies
├── .env                   # Local only (API key & model; ignored by Git)
├── database/
│   └── maintenance.db     # SQLite database (created automatically at runtime)
├── sample_inputs/
│   └── sample_inputs.txt  # Tested maintenance complaint examples
├── sample_outputs/
│   └── sample_output.json # Corresponding validated JSON outputs
└── README.md
```

## How Classification, Priority & SQL Storage Work

### 1. Classification Logic (`classifier.py` + `prompt.py`)
Complaints are analyzed by the Groq LLM with `temperature=0` for consistent, deterministic results:
- **Electrical:** Wiring, power supply, motor electrical faults, circuits, or electrical hazards.
- **Mechanical:** Belts, rollers, bearings, gears, physical wear, leaks, or mechanical noise.
- **Sensor:** Temperature, pressure, proximity, or other sensors giving missing/faulty readings.
- **Unknown:** Ambiguous complaints where the issue cannot be clearly identified.

### 2. Priority Assignment
| Priority | Criteria |
| :--- | :--- |
| **High** | Equipment has stopped, safety/electrical hazard, or serious overheating |
| **Medium** | Machine operating with reduced efficiency or degraded performance |
| **Low** | Minor noise or non-critical maintenance requirement |

### 3. Why LLM-Based Classification Was Selected
Rule-based keyword matching is simpler to build, but it breaks when employees describe faults using different phrasing (for example, *"the machine shut off and smells burnt"* without using the word *"wiring"*). Combining an LLM with strict Pydantic validation handles varied natural language reliably while guaranteeing only allowed categories and priorities are returned.

### 4. SQL Storage (`database.py`)
Records are stored in `database/maintenance.db` inside the `maintenance_complaints` table:

| Column | Data Type | Purpose |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique record ID |
| `complaint` | `TEXT NOT NULL` | Original maintenance complaint |
| `category` | `TEXT NOT NULL` | Classified issue category |
| `priority` | `TEXT NOT NULL` | Assigned priority level |
| `created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | Record creation time |

## Issues Faced & How They Were Solved
- **Switching from OpenAI to a Free LLM Provider & Deprecated Model IDs:** The Reference Material uses `langchain-openai` as its example stack, and older Groq Llama IDs (`llama-3.1-8b-instant` and `llama-3.3-70b-versatile`) were deprecated on Groq's Free/Developer tiers in August 2026.  
  **Solution:** Replaced `langchain-openai` with `langchain-groq`, set the default model to `openai/gpt-oss-20b` (current Groq production model), and made the model configurable via `LLM_MODEL` in `.env` so it can be changed anytime without editing code.

## Setup & Installation
1. Activate the virtual environment from the repository root:
   ```powershell
   venv\Scripts\activate
   ```
2. Move into the Task 1 folder and install dependencies:
   ```powershell
   cd task-1-maintenance-agent
   pip install -r requirements.txt
   ```
3. Add your Groq API key to `task-1-maintenance-agent/.env` (never commit this file):
   ```text
   LLM_API_KEY=your_groq_api_key_here
   LLM_MODEL=openai/gpt-oss-20b
   ```

## How to Run & Test
```powershell
python main.py
```

Enter a maintenance complaint when prompted. The application prints the validated JSON, saves the record to `database/maintenance.db`, and displays the record ID and total stored count.

## Sample Inputs & Outputs

**Single Run Example:**
```text
Enter maintenance complaint: Motor wiring is damaged

Structured Output (JSON):
{
    "complaint": "Motor wiring is damaged",
    "category": "Electrical",
    "priority": "High"
}

Saved to SQLite successfully (Record ID: 1).
Total complaints stored in database: 1
```

**All 5 Verified Test Scenarios:**
| # | Test Input | Classified Category | Assigned Priority |
| :--- | :--- | :--- | :--- |
| 1 | Motor wiring is damaged | `Electrical` | `High` |
| 2 | Conveyor belt is making noise | `Mechanical` | `Low` |
| 3 | Temperature sensor is not responding | `Sensor` | `Medium` |
| 4 | Machine has stopped due to overheating | `Electrical` | `High` |
| 5 | Something is wrong with the machine | `Unknown` | `Low` |

*(Full files are available in `sample_inputs/sample_inputs.txt` and `sample_outputs/sample_output.json`.)*

## Limitations & Production Improvements
- **Limitations:**
  - Depends on external Groq API availability and network connectivity.
  - SQLite is single-file local storage and is not designed for heavy concurrent writes.
  - No user authentication, role-based access, or full LLM prompt/response audit logging.
- **Production Improvements:**
  - Migrate from SQLite to PostgreSQL for concurrent multi-user reliability.
  - Add authentication, authorization, and detailed audit logging.
  - Route `High` priority alerts through a human-in-the-loop approval workflow before dispatching technicians.
  - Expose the agent behind a secured REST API with monitoring, retries, and automated unit tests.