# CARENEXUS | Start here
**Health Facility Knowledge & Operations Assistant — Group 3**

This is a local-first academic prototype. The four mentor-provided PDFs (985 pages) and 2,029 extracted text chunks are already included. Attendance, inventory, schedules and referrals are explicitly synthetic. No real patient records are needed. The interface is pink and black, with online Pexels photographs, a role-based staff workspace and a calendar.

## Quick route (full version)
After installing Python 3.11 and extracting the ZIP, double-click `SETUP_FULL.bat` to install dependencies. Edit `.env` with your API key, run `INDEX_KNOWLEDGE.bat`, then `START_FULL.bat`. See below for equivalent commands, deployment and troubleshooting. For the new conversation and recorded voice features, see `docs/VERSION_2.md`.

## 1. Install on Windows
1. Install **Python 3.11 (64-bit)** from https://www.python.org/downloads/windows/ . During setup tick **Add python.exe to PATH**. Python 3.11 is recommended for package compatibility; you do not have to uninstall your other Python versions.
2. Install **Visual Studio Code** from https://code.visualstudio.com/ and **Git for Windows** from https://git-scm.com/download/win . Restart VS Code after installing.
3. In VS Code Extensions (`Ctrl+Shift+X`) install **Python** and **Pylance** by Microsoft; optionally install Python Debugger, GitHub Pull Requests, and Container Tools. You do not need XAMPP, PHP, Node.js, PostgreSQL or Docker Desktop for local preview. SQLite is built into Python; the Chroma database is created by the Python application. Dockerfile is supplied for Railway.
4. Extract the ZIP using **Extract All**. Open the inner `CareNexus` folder in VS Code (File → Open Folder). You should see `app`, `data`, `tests`, `requirements.txt`, `START_HERE.md`, `Dockerfile` and `.env.example`.
5. In VS Code select Terminal → New Terminal. Run these in PowerShell, one at a time:

```powershell
py -3.11 --version
git --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements-preview.txt
```
If `py` is not recognised, install Python or use `python --version`, and if that is 3.11, replace `py -3.11` with `python`. Using the virtual environment executable directly avoids PowerShell activation restrictions. In VS Code use Ctrl+Shift+P → Python: Select Interpreter → `.venv\Scripts\python.exe`.

## 2. Open the working preview before connecting AI
Run this (or double-click `START_PREVIEW.bat`):

```powershell
$env:EMBEDDING_PROVIDER='offline'
$env:PREVIEW_MODE='true'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open Edge/Chrome and enter **http://127.0.0.1:8000**. Do not open `index.html` directly. Keep the terminal running. Press Ctrl+C to stop it.

Click **Staff sign in**. Three fictional accounts (shared demo only):

| Email | Password | Role |
|---|---|---|
| admin@carenexus.demo | CareDemo2026! | Administrator |
| operations@carenexus.demo | CareDemo2026! | Records / Operations |
| worker@carenexus.demo | CareDemo2026! | Health Worker |

The landing page also has quick role buttons. In preview mode, the dashboard, calendar, tasks, operations, source search, reference locators, access control and reports work without any API key. The LLM is deliberately disabled. The interface labels keyword search as fallback, not semantic AI.

## 3. Enable the real AI (required before final submission)
Stop the preview with Ctrl+C. In the same terminal run:

```powershell
Remove-Item Env:PREVIEW_MODE -ErrorAction SilentlyContinue
Remove-Item Env:EMBEDDING_PROVIDER -ErrorAction SilentlyContinue
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pip install -r requirements-local.txt
```
`requirements-local.txt` includes ChromaDB and sentence-transformers. The initial installation and first model download require internet and may be substantial. Do not overwrite `.env` if you already configured it.

1. Visit https://console.groq.com/keys and create an API key, subject to account eligibility/limits. Copy the key into the private `.env` file, after `GROQ_API_KEY=`. Keep `LLM_PROVIDER=groq`, `EMBEDDING_PROVIDER=local`. The default chat model matches the lectures; if the provider says it is unavailable, choose a currently supported tool-capable model from its console and change `GROQ_MODEL`. Never post keys in group chats or GitHub.
2. Save `.env`. Build the Chroma index:

```powershell
.\.venv\Scripts\python.exe -m app.rag.ingest
```
The script should print `Indexed 2029 of 2029 chunks` for the original supplied corpus. A local all-MiniLM-L6-v2 model is downloaded on first use. The index is persisted in `storage/chroma_db`; unchanged content/model hashes reuse the collection. If you get an error, do not claim semantic search succeeded. Read the terminal message.
3. Start the full application:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Refresh the browser. Try `What are the strategic objectives of the National Digital Health Roadmap?` and open **View evidence**. It should display a RAG answer, page references and the retrieval method when both the API and Chroma work. A fallback label or reference-only status means the full pipeline has not succeeded. For tool calling try `Which supplies are running low?` and inspect the tool evidence. In the admin account ask `How many visits were recorded last month?`. Try `What time should I go to bed?` and a patient-specific prescription question to verify safe responses.

### Alternative: hosted embeddings without a local model download
Install `requirements.txt` instead of `requirements-local.txt`. Create an OpenAI API key at https://platform.openai.com/api-keys (API billing is separate from a ChatGPT subscription). Add `OPENAI_API_KEY=...`, set `EMBEDDING_PROVIDER=openai`, and optionally `LLM_PROVIDER=openai`. Default hosted embedding model is `text-embedding-3-small` and hosted chat model `gpt-4.1-mini`; verify account access. Run the ingestion command again. Do not mix local and hosted vectors; model/content changes create a distinct collection. Hosted APIs can incur charges and transfer approved reference text to the provider. Use only authorised public/non-sensitive information.

## 4. Verify the application
- API health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs (sign in through the website first for authenticated routes; same-origin cookie)
- Automated offline tests: `.\.venv\Scripts\python.exe -m pytest -q` (31 tests passed during version 2 authoring)
- Offline evaluation: `.\.venv\Scripts\python.exe -m tests.evaluate` (40/40 checks passed on supplied demo records; not live AI accuracy)
- Configured retrieval: `.\.venv\Scripts\python.exe -m tests.evaluate --semantic` (verify result actually says semantic cosine; if keyword fallback appears, fix embedding configuration).
- Hosted end-to-end status smoke test: `.\.venv\Scripts\python.exe -m tests.live_check` (requires valid API credentials; may incur cost). Inspect `storage/live-evaluation.json`, confirm the exact source passages and numbers, and record genuine failures. This has not been run by the package author.
- Open the AI Evaluation screen as admin to see the measured offline checks. The run button executes the offline suite; it does not pretend to evaluate an unconfigured hosted model.

## 5. Calendar and additional features
In My Calendar, choose any date in the month grid or type a date into the date-jump field. Use previous/next month and Today. Enter title, time, type, notes and click **Confirm & add event**. Admin may publish a facility-wide event; ordinary staff see published events and only their own personal events. Search by event name or ISO date. A calendar request in chat opens the form for confirmation; it does not silently schedule anything. Tasks, saved answers, feedback and events are persisted locally in SQLite. In-app upcoming event counts work; no background push/SMS notification service is connected.

## 6. Put it on GitHub and work as a team
Use a **private** repository for the provided PDFs/extracted content. Verify document redistribution, cloud processing and licensing permissions with your mentor before uploading them; if not allowed, do not upload those materials. The hosted PDF route redirects to official publication pages instead of serving the copies. See `docs/SOURCES.md` and `docs/TEAMWORK.md`. Do not include `.env` or `storage/` in commits.

Create the private GitHub repo named `carenexus-group-3` and invite your teammates. The repo should be created without an initial README because one is already included. Run:

```powershell
git init
git add .
git status
git commit -m "Initialize CareNexus prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/carenexus-group-3.git
git push -u origin main
```
Replace `YOUR-USERNAME`. Git may ask you to authenticate. Each member must make genuine changes under their own account and use issues, branches, pull requests and peer review. The initial generated prototype is not evidence of individual teamwork. See TEAMWORK.md.

## 7. Railway deployment
1. Ensure the full local AI works, and that you have permission to host the knowledge base. Use a private repo. Create a Railway account at https://railway.com/ . Check current costs before activating services.
2. New Project → Deploy from GitHub repo. Select your private CareNexus repository and authorise access. The included Dockerfile installs the hosted requirements and starts Uvicorn on `0.0.0.0:$PORT`.
3. Add variables to the service (not the GitHub repo):

```
LLM_PROVIDER=openai
OPENAI_API_KEY=<your actual key>
OPENAI_MODEL=gpt-4.1-mini
EMBEDDING_PROVIDER=openai
STORAGE_DIR=/app/storage
COOKIE_SECURE=true
ENABLE_PDF_VIEW=false
ALLOW_DEMO_IMPORT=false
DEMO_MODE=false
ADMIN_EMAIL=<your chosen admin email>
ADMIN_PASSWORD=<strong unique password>
CHAT_HOURLY_LIMIT=30
```
Use a fresh volume for the private deployment (do not carry over public demo users). Admin can create private staff accounts in the Staff Accounts screen. For a short class demonstration on a separate service you may choose `DEMO_MODE=true` with synthetic data only; shared demo accounts are not private, and the usage limit is per account per hour. Disable or delete demo deployment afterwards. Never share a real administrator password or open a public paid API proxy.
4. Attach a Railway volume mounted at `/app/storage`. Both SQLite and Chroma persist there. Default hosted embedding model is `text-embedding-3-small`. First RAG search may build the index and take longer. Use the hosted service shell to run `python -m app.rag.ingest` if available, or use a single first search and monitor logs; subsequent requests reuse the same model/content index. Do not set the production embedding provider to local unless you include its dependencies and resources.
5. Healthcheck Path: `/health` (already in `railway.json`). Generate a public domain from Networking → Public Networking. Test `/health`, sign in, test calendar, document search, an AI answer and a guardrail. A healthy endpoint only proves the app responds, not that every AI service works. Copy the actual live URL into README and the presentation. This ZIP has not been deployed to Railway for you.

## 8. Optional Lecture 7 experiment
See `experiments/README.md`. The supplied LoRA script, 36 synthetic examples and 10 distinct test prompts support a separate model adaptation exercise. This requires its own dependencies and model download/compute. No adapter or trained scores are included. The main project does not depend on this experiment.

## 9. If something goes wrong
- `ModuleNotFoundError`: use the same `.venv\Scripts\python.exe` to install packages and start the server.
- `Address already in use`: stop previous terminal with Ctrl+C or change `--port 8000` to `--port 8001`, then open matching address.
- Photos not appearing: images use online Pexels links; network restrictions can prevent them loading. Branded backgrounds remain. Download licensed images from the credited pages and place them in `app/static/assets/` if desired; change URLs in index.html and app.js. No local photos were downloaded during authoring.
- Reference-only answer: API key missing/invalid, provider/model unavailable, rate limit, or unsupported model output. Check terminal/config. Keyword fallback means vector search did not run successfully. Run ingestion and verify credentials.
- Demo password changed: quick login buttons use the supplied default; use the form manually with your configured password. Existing persisted accounts do not automatically reset when environment variables change. For a clean demo, stop the server, rename `storage/` as a backup and restart; this also resets saved events and indexes.
- Use a private test account and no real personal/patient data, even for testing.
