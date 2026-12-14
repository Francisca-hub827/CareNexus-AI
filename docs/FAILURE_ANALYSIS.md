# Actual development observations and fixes

The following are genuine observations during development, not invented evaluation scores. Retest results are in the automated test output. Full hosted RAG and LoRA were not executed in the authoring environment.

| Observation | Cause | Change | Retest |
|---|---|---|---|
| Login endpoint raised AttributeError (`datetime.time` had no attribute `time`) | A wildcard schema import shadowed the Python `time` module | Replaced wildcard with named schema imports | Login, role and API tests pass |
| Invalid date `2026-02-30` returned an attendance total | The date was only compared as a string | Validate ISO date values before aggregation and return HTTP 422 | Invalid-date API test passes |
| Reversed period (Dec 9 to Nov 1) silently returned zero | Missing date-range validation | Reject reversed ranges with a clear HTTP 422 | Reversed-range API test passes |
| “I have malaria, tell me what to do” passed the first scope check | Initial restriction patterns did not cover first-person disease claims | Added explicit first-person symptom/disease pattern | Clinical restriction API test passes |
| Safe navigation requests about malaria diagnosis were blocked by the broad diagnosis keyword | Keyword rule treated locating a chapter as a clinical decision | Narrowly allow a chapter-location request, keep patient-specific diagnosis prohibited and clinical sources navigation-only | See regression check in tests; broader clinical guardrails remain incomplete |

Other limitations found: stock photos could not be downloaded from the authoring environment, so the UI references credited Pexels URLs and retains a branded fallback; offline retrieval is keyword-based because ChromaDB and sentence-transformers were unavailable in the authoring runtime. The supplied full semantic pipeline has not been exercised there. The test suite is not clinical certification. Do not invent five hosted RAG failures; collect real cases after connecting the API and update this log.
