# CareNexus — Knowledge that cares
**Group 3 | Health Facility Knowledge & Operations Assistant**

A pink-and-black staff-facing AI engineering prototype for Sierra Leone. It combines supplied health reference documents with clearly labelled synthetic facility operations, rather than attempting medical diagnosis. The problem is slow document lookup and manual operational reporting. Target users are health workers, records/operations officers and facility administrators. Intended measurable outcomes: document retrieval hit rate on a labelled set, exact arithmetic reconciliation, correct refusal of unsupported/out-of-scope questions, and completion of staff workflows through a browser.

## Start
Follow [START_HERE.md](START_HERE.md) for precise Windows setup, preview, live AI, GitHub and Railway instructions. Python 3.11 recommended. Use the supplied ZIP, not a static HTML file. Preview commands:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-preview.txt
$env:PREVIEW_MODE='true'
$env:EMBEDDING_PROVIDER='offline'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## Architecture
```mermaid
flowchart LR
 U[Staff browser] --> API[FastAPI / Pydantic]
 API --> AUTH[Session and role validation]
 AUTH --> S[AI service and input guardrails]
 S --> R[Query rewriting / retrieval]
 R --> V[Chroma vector store]
 V --> E[Evidence and source metadata]
 E --> L[Hosted LLM]
 S --> T[Authorised deterministic tools]
 T --> D[Synthetic CSV and SQLite]
 L --> API
 T --> API
 API --> U
```
The indexing pipeline is PDF text → overlapping page-bound chunks → embeddings → persistent Chroma. SHA-256 includes corpus and embedding model. Chroma stores IDs, page/category metadata, vectors and document chunks. Retrieval uses a source filter and cosine distance; a clearly labelled offline keyword fallback is separate. The generation pipeline sends selected evidence to a configured LLM via Groq or OpenAI-compatible REST. It validates returned citation IDs and rejects certain unsafe output. Tool calls are limited to an authorised allowlist; the backend uses validated, server-resolved filters and performs exact calculations. All persistent personal calendar/history/tasks use SQLite with hashed passwords and session tokens; the actual demo has no real patient data. Direct HTTP SDK-style calls replace LangChain orchestration to keep the runtime smaller; the architecture follows the same lecture concepts, but is not a line-for-line recreation.

## Features
Public landing page, three staff roles, protected workspace, ChatGPT-style assistant with suggested prompts and source filters, saved answers and recent threads, read-aloud and browser voice input, source-linked search and PDF viewer/official publication links, attendance trends and date filters, stock thresholds, supply delivery simulation, fictional service/referral directories, rule-based alerts, personal and administrator-published facility calendar with date jump and search, task list, learning quizzes, readiness self-checklist, CSV import validation, printable operational report/CSV export, evaluation screen, feedback, theme and text size settings. The knowledge base contains four supplied documents; older clinical references are navigation/terminology only. The project includes a separate untrained optional LoRA experiment script. See [docs/FEATURES.md](docs/FEATURES.md).

## API
`GET /health`, `GET /docs`, `POST /api/login`, `POST /api/chat`, `GET /api/search`, `GET /api/documents`, `GET /api/dashboard`, `GET /api/attendance`, `GET /api/inventory`, `GET /api/services`, `GET /api/referrals`, `GET/POST /api/events`, `GET /api/report`, `GET /api/report.csv`, `POST /api/import/{name}`, `GET/POST /api/evaluation`, staff/task/history endpoints. Role restrictions are enforced server-side.

## Data and evaluation
Original PDFs were supplied by the mentor and are not assumed to be updated clinical protocols. All four are included for local academic use. See [source register](docs/SOURCES.md). Operations records are synthetic; source files do not contain actual facility counts, hours or stock levels. No real patient names or individual health records are collected.

Actual authoring checks: 40/40 offline retrieval, guardrail and deterministic-tool checks; 14/31 automated API/conversation tests (including mocked provider calls). These do **not** measure end-to-end hosted RAG accuracy or clinical safety. See [evaluation results](docs/evaluation-results.json) and [failure analysis](docs/FAILURE_ANALYSIS.md). Run configured semantic and live API tests after installing dependencies and entering valid keys. No fake model scores, team contributions or live deployment are claimed.

## Deployment
Dockerfile and Railway configuration supplied. Mount volume `/app/storage`; configure private environment variables and `/health`. **Live URL: not deployed yet — replace with verified class deployment URL.**

## Limitations
Academic demonstration, not production healthcare software. Do not use it for diagnosis, prescriptions, triage, medical decisions or patient data. Keyword/scope and evidence checks are imperfect; source retrieval is not proof of correctness. Historical clinical documents must be checked against current official guidance. Browser voice depends on browser support, external photographs depend on network, conversations are stored but each question is answered independently (no long-term contextual chat memory). No external reminder delivery, live stock integrations or patient appointment booking. The local Chroma/embedding stack and hosted API were not runnable in the authoring environment, and a browser smoke test was blocked by its browser policy; local UI visual inspection must be done on your PC. SQLite rather than PostgreSQL is a deliberate simplification; all persisted state is on the local/Railway volume. Source replacement uses the re-ingestion command rather than a live arbitrary-document upload. LoRA experiment is not trained or integrated. See START_HERE for next steps and source restrictions.


Version 2 conversational and voice improvements: see `docs/VERSION_2.md`.
