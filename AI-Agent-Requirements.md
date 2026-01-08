# AI Agent Example Application — Requirements

Last updated: 2025-12-11

This document describes functional and non-functional requirements, API contracts, architecture, acceptance criteria, and developer guidance for an example AI Agent application. The app demonstrates an Agent-driven conversational system using Ollama for LLM inference, LangChain or LangGraph for orchestration, and ChromaDB for RAG (retrieval-augmented generation). It also specifies documentation and code-commenting requirements.

---

## 1) Purpose / Overview
- Build a demonstration web application that shows how an AI Agent interacts with users via a simple web UI.
- Key components:
  - Frontend: simple web page (Flask)
  - Backend API: FastAPI, orchestrating the Agent and streaming responses
  - Agent: LangChain or LangGraph adapter using Ollama LLM
  - RAG: ChromaDB vector store + embeddings for retrieval
  - Tools: definable tool interfaces the Agent can call (e.g., calculator, web_search)

---

## 2) High-level Architecture
- Frontend (Flask): simple page with a query box, streaming response area, and RAG source citations.
- Backend (FastAPI): exposes endpoints to accept queries, stream responses, provide health/status, and host tool endpoints.
- Agent layer:
  - Adapter(s) for LangChain and/or LangGraph (pluggable)
  - OllamaAdapter for model calls and streaming
  - EmbeddingProvider abstraction (default = sentence-transformers mini model)
  - RAG integration with ChromaDB
- Storage:
  - ChromaDB for vector embeddings and metadata
  - Optional lightweight persistent store for sessions/transcripts (SQLite/TinyDB)
- Dev / local deployment:
  - Docker Compose with services for Ollama, Chroma (if needed), FastAPI, Flask, and optional ingestion tooling

---

## 3) New: Code Commenting Requirement
All generated project code must include comments explaining the intent and key implementation details. Comments should be present:
- For non-obvious logic, algorithms, and branching decisions.
- Around integrations (Ollama calls, embedding creation, vector search, tool invocation).
- For public functions/classes explaining inputs/outputs and side effects.
Omit comments only where the code is tiny, obvious, and self-explanatory (e.g., one-line simple getters/setters or trivial variable assignments).

---

## 4) New: Setup & Installation Documentation Requirement
The repository MUST include a clear, step-by-step "Setup & Installation" section in the README (or a separate SETUP.md) that explains how to run the application locally and in a containerized environment. At minimum, document:
- Prerequisites:
  - Supported OSes (Linux, macOS, Windows WSL) if applicable
  - Python version (>= 3.10 / 3.11)
  - Docker & Docker Compose versions (if using Docker)
  - Any system packages required for ChromaDB or Ollama
- Installing Ollama:
  - Link to official Ollama installation and local usage instructions
  - Example Ollama model pull/run commands and required host/port configuration
- Installing/Running ChromaDB:
  - Local persistence path, example commands, and any DB init steps
- Python virtualenv & dependencies:
  - Example commands to create venv, install requirements, and run lint/tests
- Environment variables and configuration:
  - List all env vars (OLLAMA_URL, OLLAMA_MODEL, CHROMA_DIR, EMBEDDING_PROVIDER, FASTAPI_HOST, etc.) with example values
  - Describe optional settings (STREAMING_CHUNK_SIZE, RAG_K, CHUNK_SIZE, CHUNK_OVERLAP)
- Docker Compose:
  - Provide a docker-compose.yml and example `docker compose up` instructions
- Ingesting sample data:
  - How to run ingestion scripts, supported file formats (.txt/.md/.pdf), and sample dataset location
- Troubleshooting:
  - Common errors and remedies (Ollama not reachable, missing embeddings, Chroma index rebuild)
- Security notes:
  - How to set demo tokens for tools, and how to configure authentication for production
- Cleanup / Reset:
  - How to clear Chroma index and rebuild

The installation docs must be detailed enough for an engineer unfamiliar with the project to get the demo running locally.

---

## 5) Goals & Success Criteria
- Functional:
  - Users can enter queries via web UI and receive agent answers.
  - RAG-sourced documents are used and cited in responses.
  - Agent tool calls execute and their outputs are returned to the UI.
- UX:
  - Support streaming of responses (SSE or WebSocket) or progressive chunking.
  - Display source citations and tool invocation events clearly.
- Extensibility:
  - Swap LangChain <-> LangGraph via adapter pattern without changing frontend or API contracts.
- Reproducibility:
  - Project starts with Docker Compose for local development of all required services.
- Tests:
  - Unit tests for embeddings, retrieval, and agent adapter; at least one E2E test verifying citations.

---

## 6) Components & Responsibilities (detailed)
- Flask frontend (app/frontend)
  - HTML page: input box, streaming output area, RAG sources section, tool-output display.
  - Client uses fetch + EventSource (SSE) or WebSocket to call FastAPI.
  - Provide sample UI/UX interactions in README examples.

- FastAPI backend (app/api)
  - POST /api/query:
    - Request: { query, session_id?, stream?: bool, top_k?: int }
    - Streams token chunks, rag_sources, tool_call, tool_result, final event types.
  - GET /api/status:
    - Health of Ollama, Chroma, and other downstream dependencies.
  - GET /api/session/{id}/history (optional)
  - POST /api/tools/{tool_name}:
    - Tool endpoints for operations the Agent might perform (search, calculator, etc.)
  - Security:
    - Require internal token header for modifying tools in demo mode; explain in setup docs.

- Agent orchestration (app/agent)
  - Agent adapter interface: ask(query, session_id=None, stream=False) -> generator/iterator of events.
  - Event types:
    - token_chunk
    - rag_sources
    - tool_call
    - tool_result
    - final
  - Ollama integration:
    - HTTP client with retries/timeouts and streaming support.
  - EmbeddingProvider abstraction with default of sentence-transformers/all-MiniLM-L6-v2.
  - RAG pipeline with chunking, embedding, and ChromaDB storage and retrieval.
  - Tool interface: name, description, schema, call function or API endpoint.

- ChromaDB setup (app/vectorstore)
  - Document schema: id, text_chunk, metadata { source, url, doc_id, chunk_index, created_at }.
  - Ingest script (ingest_docs.py) for .txt/.md/.pdf with chunk size and overlap config.
  - Configuration for persistence directory, metric, and k retrieval parameter.

- Configuration
  - Central config module reading env vars and falling back to sensible defaults.
  - Required vars and sample .env.example file.

---

## 7) API Contracts / Payloads (examples)
- POST /api/query
  - Request JSON:
    - query: string
    - session_id: string (optional)
    - stream: boolean (optional)
    - top_k: int (optional)
  - Streaming events (examples):
    - { "type": "token_chunk", "text": "partial text..." }
    - { "type": "rag_sources", "sources": [ { id, source, score, snippet } ] }
    - { "type": "tool_call", "tool": "search", "args": {...} }
    - { "type": "tool_result", "tool": "search", "result": {...} }
    - { "type": "final", "text": "...", "sources": [...] }
  - Non-streaming final JSON:
    - { "text": string, "sources": [...], "tool_calls": [...], "session_id": string }

- POST /api/tools/{tool_name}
  - Tool-specific request/response schema but returned in a standard wrapper:
    - { "ok": true, "tool": "name", "result": {...}, "error": null }

---

## 8) RAG specifics
- Ingestion:
  - Supported sources: local files (.txt, .md, .pdf), web-scrape ingestion (basic).
  - Chunking defaults: ~500 tokens with ~20% overlap (configurable).
- Embeddings:
  - EmbeddingProvider abstraction; default local sentence-transformers.
  - Fallback: use Ollama embeddings if available or other external provider.
- Retrieval:
  - Default top_k = 4; optional LLM-based re-ranking.
  - Each returned source includes a short snippet (e.g., 200 chars) and metadata.

---

## 9) Agent Behavior & Safety
- System prompt instructs Agent to:
  - Cite RAG sources for factual claims.
  - Use tools only via the defined Tool interface.
  - Refrain from executing arbitrary code or exposing secrets.
- Hallucination mitigation:
  - If low confidence, the Agent should respond with uncertainty and provide sources.
- Rate limiting:
  - Per-session throttles and global request limits to Ollama.
- Security:
  - Validate inputs and tool invocations.
  - Protect tool endpoints and mutation operations with tokens/auth.
  - No direct execution of user-provided code on the backend.

---

## 10) Non-functional Requirements
- Tech stack:
  - Python >= 3.10/3.11, Flask (frontend), FastAPI + Uvicorn (API), LangChain or LangGraph (Agent), Ollama (LLM), ChromaDB (vector store), sentence-transformers (embeddings).
- Performance:
  - Support streaming to reduce perceived latency.
  - RAG retrieval latency target: < 200 ms on small local demo datasets.
- Observability:
  - JSON structured logging, /api/status health checks, and simple telemetry for errors/timeouts.
- Testability:
  - Unit tests for core pieces and E2E test verifying at least one citation is returned during a sample query.
- Portability:
  - Docker Compose for local development and reproducible demo runs.

---

## 11) Developer Ergonomics & Extensibility
- Adapter patterns:
  - LLMAdapter (e.g., OllamaAdapter), AgentAdapter (LangChainAgentAdapter, LangGraphAgentAdapter), EmbeddingProvider interface.
- Local CLI / scripts:
  - start.sh, ingest_docs.py, rebuild_index.sh, run_tests.sh with usage examples in README.
- Documentation:
  - README with Quick Start, environment variables, ingestion and sample queries, and how to switch adapters.

---

## 12) Acceptance Criteria (concrete)
- Manual:
  - Run the system locally, submit a factual query, and receive a response that contains at least one ChromaDB citation.
  - Run a query that requires a tool (e.g., calculator) and observe the tool call and result in UI.
- Automated:
  - Unit tests that cover embedding provider and retrieval logic (>= 80% coverage for core modules).
  - E2E test that brings up a minimal stack, posts a query, and asserts that the response contains a "sources" field.
- Security:
  - No endpoints allow arbitrary shell or code execution.
  - Tool endpoints require an internal token (demo token acceptable for local).

---

## 13) Minimal Viable Implementation Plan (milestones)
- M1 (scaffold & plumbing) — 1–2 days
  - Project skeleton, Flask page, FastAPI /api/query stub, basic config, Docker Compose skeleton.
- M2 (LLM & streaming) — 1–2 days
  - Ollama client with streaming support, basic prompt-response, frontend streaming display.
- M3 (RAG & Chroma) — 2–3 days
  - Ingest sample docs, build embeddings, implement retrieval, and include citations.
- M4 (Agent + tools) — 2–3 days
  - Implement agent adapter (LangChain), sample tools (calculator, web_search), and tool call displays.
- M5 (tests, docs, polish) — 1–2 days
  - Unit & E2E tests, README & SETUP.md, sample data, and code comments.

---

## 14) Risks & Mitigations
- Ollama embedding support: provide a sentence-transformers fallback.
- Chroma storage size: document small demo dataset and how to clear/rebuild the index.
- LangChain vs LangGraph API mismatch: use adapter pattern to localize framework differences.

---

## 15) Deliverables
- Source code with clear layout and comments (per the Code Commenting Requirement).
- Docker Compose file and example configs.
- README and SETUP.md covering complete setup and troubleshooting.
- Script(s) for ingestion and index rebuild.
- Unit and E2E tests.
- Sample dataset and example queries.

---

## 16) Appendices

### A — Example environment variables (.env.example)
- OLLAMA_URL=http://localhost:11434
- OLLAMA_MODEL=ollama-model-name
- CHROMA_DIR=./data/chroma
- EMBEDDING_PROVIDER=sentence-transformers/all-MiniLM-L6-v2
- FASTAPI_HOST=0.0.0.0
- FASTAPI_PORT=8000
- STREAMING_CHUNK_SIZE=64
- RAG_K=4
- CHUNK_SIZE=500
- CHUNK_OVERLAP=100
- DEMO_TOOL_TOKEN=my_demo_token

### B — Recommended repository layout
- README.md / SETUP.md
- docker-compose.yml
- app/
  - frontend/ (Flask pages, static, templates)
  - api/ (FastAPI app)
  - agent/ (adapters, orchestrator)
  - vectorstore/ (ingestion, Chroma helpers)
  - tools/ (tool implementations)
  - tests/ (unit + e2e)
- scripts/
  - ingest_docs.py
  - rebuild_index.sh
  - start.sh
  - run_tests.sh

---

If anything in this spec should be changed (scope/tech stack/targets), or you'd like a prioritized issue list and ready-to-open GitHub issues mapped to the milestones, tell me which output you want next and I will produce it (for example: project skeleton files, Docker Compose and minimal code stubs with comments, or a task/issue list).