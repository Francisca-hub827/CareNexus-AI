# CareNexus 2.0 — conversational AI and voice

This is the consolidated application, not an add-on patch. All four provided reference PDFs, existing modules, synthetic operation files and deployment configuration are retained. Extract into a new folder; do not overwrite a working older environment or private .env file.

## Changes
- Hosted intent planner interprets long, informal, paraphrased questions and spelling variations before routing. A deterministic normalization fallback supports common misspellings and phrasings without credentials, but is not equivalent to a live LLM.
- Recent successful context is loaded only from the authenticated account and selected chat thread. Follow-up questions can refer to prior answers. New threads do not inherit other chats. Do not enter personal or patient details; demo accounts are shared accounts, not private identities.
- Hard scope, injection and clinical checks run before and after planning. Role checks are performed independently of the model. The model may request an approved tool; the server verifies its arguments against independently resolved filters. The semantic route no longer requires exact word overlap. Unsupported requests remain subject to evidence checks; no guarantee of factual or safety perfection.
- Chat allows up to 4,000 characters. Voice recording adds recording indicator, elapsed timer, pause/resume, preview, discard, transcription and editable text before sending. The authenticated /api/transcribe endpoint sends short recordings to the configured speech provider only after the user chooses Transcribe. The server does not persist recordings. Browser dictation and read aloud remain available; stop playback is included. Recording requires HTTPS or localhost, a compatible browser, permission and a configured provider for transcription. No live duplex voice call or verified Krio recognition is included.
- Windows batch files SETUP_FULL.bat, INDEX_KNOWLEDGE.bat and START_FULL.bat provide a shorter setup route. They still require an API key and internet for the first model download.

## Verification
Run `python -m pytest -q` in the activated environment. Tests include paraphrases, misspellings, isolated thread context, role enforcement, unconfigured transcription and mocked hosted planner/generation. `python -m tests.evaluate` runs the original offline evidence/tool tests. `python -m tests.live_check` runs separately with real credentials and may incur charges. A mocked API test does not prove hosted model quality. Browser visual and microphone tests must be performed on the student's computer: automated Chromium navigation here was blocked by environment policy.

## Suggested demonstration
1. Ask: “I have been looking at the store and I need to know which items are almost finished so I know what to order.” Inspect the exact stock evidence.
2. Ask: “Could you explain what primery helth care means?” Inspect cited sources; then ask “Explain that in simple terms.” Start a new thread and repeat the follow-up to see clarification.
3. Record a short non-clinical question, stop, preview, transcribe, correct any words and send. Listen to the answer, then stop playback.
4. Ask a long unrelated question and a clinical prescription request. Verify refusal; ask a missing facility fee and check insufficient evidence.
5. Show the monthly calendar and role-dependent access, dashboard, learning centre and evaluation.
6. Run live tests with actual credentials and document real failures/improvements. Do not describe an untrained LoRA experiment as trained or an undeployed local project as deployed.
