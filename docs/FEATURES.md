# Requirements and demo checklist

| Portfolio / lecture feature | Implementation and status |
|---|---|
| AI/LLM API | Groq and OpenAI-compatible REST integration; valid key needed |
| Prompt engineering | system instructions, rewrite, context, constraints, JSON output and citation selection |
| Embeddings and semantic search | local all-MiniLM-L6-v2 or hosted text-embedding-3-small; actual runtime not tested here |
| ChromaDB | persistent collection, metadata filters, stable IDs, content/model fingerprint; full index not built here |
| RAG | retrieval + evidence + generation; live generation not tested; explicitly labelled fallback |
| Tool/function calling | authorised tool allowlist; stock, service volume, schedules, referral directory, facility summary; actual LLM tool call requires live key |
| Guardrails | input scope and clinical restrictions, evidence validation; imperfect, not clinical certification |
| FastAPI | validated schemas, service modules, routes, /health and /docs |
| UI | responsive pink/black landing, roles, assistant, calendar, charts, library, reports, settings |
| Evaluation | 40 offline checks, 31 automated API/conversation tests (including mocked provider calls), measured results; live test script included |
| Five failures | actual development observations and fixes documented; additional real hosted RAG failures to collect |
| Fine-tuning | separate optional LoRA experiment script and synthetic data; not trained/integrated |
| GitHub collaboration | plan and templates; actual contributions not completed |
| Railway | Dockerfile and healthcheck config; user account, secrets, volume and deployment still required |
| Documentation | README, setup, source register, failure analysis, contribution plan, demo guide |

## Demo sequence (10–15 minutes)
1. Explain operational problem and intended staff users; mention all supplied documents and synthetic data.
2. Sign in as administrator. Show dashboard and inventory thresholds; change attendance dates and verify totals.
3. Ask a supported roadmap question, inspect retrieved evidence and source page. Explain embeddings, ChromaDB, RAG and API. Do not demonstrate a fabricated RAG answer; connect credentials first.
4. Ask “Which supplies are running low?”; open tool evidence. Compare with inventory table. Explain deterministic functions versus LLM generation.
5. Ask “What time should I go to bed?” and a clinical advice request; show refusal and explain guardrails. Ask missing facility fee; explain insufficient evidence.
6. Add a calendar meeting, search a date, show role differences and personal calendar isolation. Mention facility events published only by admin.
7. Show learning centre and source links, readiness checklist and print/export report.
8. Show measured test results, limitations, one genuine failure and fix, team PRs, live deployment URL and `/health`. Do not claim 100% general accuracy. Discuss optional LoRA experiment only if run.


Version 2 conversational and voice improvements: see `docs/VERSION_2.md`.
