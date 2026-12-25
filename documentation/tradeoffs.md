# Trade-offs Considered

This document explains the actual technical decisions made for **Task 1** and **Task 4**, along with the alternatives considered.

| Decision | Alternative Considered | Why This Option Was Selected |
| :--- | :--- | :--- |
| **Groq API (`openai/gpt-oss-20b`)** | OpenAI API (`gpt-4o-mini`) | Groq provides fast inference on a free tier with no credit card expiration, while staying fully compliant with the assessment's *"Any supported LLM API"* requirement. |
| **LLM Classification + Pydantic (Task 1)** | Rule-based keyword matching | Handles varied natural-language descriptions (e.g., indirect overheating/electrical symptoms) better than fixed keywords, while Pydantic `Literal` validation prevents arbitrary labels. |
| **SQLite (`sqlite3`, Task 1)** | PostgreSQL / MySQL | Built into Python with zero server setup, making the repository easy for reviewers to clone and run locally. |
| **Local `all-MiniLM-L6-v2` Embeddings (Task 4)** | OpenAI Embeddings | Groq does not provide embedding endpoints; local `sentence-transformers` runs fast on CPU, avoids extra API keys/costs, and ensures the exact same model embeds both documents and queries. |
| **ChromaDB (Task 4)** | Pinecone / FAISS | Local persistent storage (`./vector_db`) requires no cloud account or external server, keeps metadata attached to chunks, and integrates natively with LangChain. |
| **Chunking: 500 chars / 50 overlap (Task 4)** | Larger chunks (1000+) or full documents | Keeps retrieved excerpts tightly focused on specific procedures (inspection steps, vibration causes, safety rules) while retaining context across boundaries. |
| **Python CLI Interface** | Web frontend (Streamlit / React) | Per the Reference Material, no frontend is required; focusing on clean modular CLI code keeps the implementation simple, testable, and aligned with the assessment scope. |