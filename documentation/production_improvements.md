# Production Improvements

Both tasks are built as functional local prototypes for evaluation. Below are the upgrades I would implement before deploying them in a real manufacturing environment.

## Task 1 — Intelligent Maintenance Agent
- **Database Migration:** Replace single-file SQLite with **PostgreSQL** to handle concurrent multi-user writes, backups, and high availability.
- **Authentication & RBAC:** Add user authentication and role-based access control so operators, technicians, and managers have appropriate permissions.
- **Human-in-the-Loop Escalation:** Require supervisor review or automated alerting for `High` priority electrical hazards and equipment stoppages before work orders are finalized.
- **Audit Logging & Monitoring:** Log full prompt versions, raw LLM responses, latency, and API errors alongside database records for traceability and debugging.
- **API & Testing Layer:** Expose the workflow via a secured REST API (e.g., FastAPI) with automated unit tests, retry logic for transient LLM failures, and fallback classification if the API is unreachable.

## Task 4 — Retrieval-Based AI Assistant (RAG Basics)
- **Similarity Score Cutoff:** Add a distance threshold so clearly irrelevant queries skip the LLM call immediately instead of passing low-relevance chunks.
- **Better Retrieval Ranking:** Combine dense vector search with keyword search (**hybrid BM25 + vector retrieval**) and a cross-encoder reranker to improve precision on technical equipment terms and part numbers.
- **Document Ingestion & Versioning:** Support PDF/DOCX/HTML OEM manuals, track document versions and effective dates, and automate incremental re-indexing when manuals are updated.
- **Metadata Filtering:** Filter retrieval by machine type, plant zone, or document category before running similarity search.
- **Automated Evaluation Framework:** Track retrieval recall, context relevance, and answer faithfulness systematically (e.g., with RAGAS) whenever prompts, chunk sizes, or embedding models change.