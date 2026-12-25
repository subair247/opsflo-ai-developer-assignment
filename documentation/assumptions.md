# Assumptions

This document lists the key assumptions made while implementing **Task 1 (Intelligent Maintenance Agent)** and **Task 4 (Retrieval-Based AI Assistant — RAG)**.

## Task 1 — Intelligent Maintenance Agent
- Complaint classification is strictly restricted to four predefined categories: `Electrical`, `Mechanical`, `Sensor`, and `Unknown`.
- Ambiguous complaints that lack technical context (e.g., *"Something is wrong with the machine"*) are classified as `Unknown` rather than inventing a fault category.
- Priority assignment is restricted to three levels (`Low`, `Medium`, `High`) based on reported safety risk, equipment downtime, production impact, and fault severity. Minor noise without reported stoppage or hazard (e.g., *"Conveyor belt is making noise"*) is treated as `Low` priority; the assessment's illustrative labels are treated as guidelines rather than rigid ground truth.
- Local SQLite storage (`database/maintenance.db`) is sufficient for demonstrating single-user persistence in this technical assessment.
- Users submit English natural-language complaints via the terminal CLI.

## Task 4 — Retrieval-Based AI Assistant (RAG Basics)
- The knowledge base consists of a small, curated set of three local `.txt` maintenance documents (`maintenance_manual.txt`, `machine_safety.txt`, `troubleshooting.txt`).
- Retrieved document chunks are treated as the **sole source of truth**; the LLM must not rely on outside knowledge.
- Questions outside the provided knowledge base (e.g., *sensor calibration* or *Who invented the telephone?*) are expected to receive a refusal message stating that sufficient information is not available.
- Static documents are indexed once into ChromaDB (`vector_db/`); if documents are edited later, the index is rebuilt manually using `build_vector_store()`.
- Both tasks run on a free-tier Groq API key loaded from local `.env` files.