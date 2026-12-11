# Code Security Review

![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-5BB5D5?labelColor=555&logo=react&logoColor=white)
![Styling](https://img.shields.io/badge/Styling-Tailwind%20CSS-38BDF8?labelColor=555&logo=tailwindcss&logoColor=white)
![Backend](https://img.shields.io/badge/Backend-FastAPI-009688?labelColor=555&logo=fastapi&logoColor=white)
![AI](https://img.shields.io/badge/AI-Gemini-8E75B2?labelColor=555&logo=googlegemini&logoColor=white)
![Pipeline](https://img.shields.io/badge/Pipeline-RAG%20%2B%20LangChain-1C3C3C?labelColor=555&logo=langchain&logoColor=white)
![Vector store](https://img.shields.io/badge/Vector%20store-ChromaDB-F2C14E?labelColor=555)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?labelColor=555&logo=python&logoColor=white)
![Hosting](https://img.shields.io/badge/Hosting-Vercel%20%2B%20Render-000000?labelColor=555&logo=vercel&logoColor=white)

A security code reviewer that uses RAG (retrieval-augmented generation): paste a Python or JavaScript file, or link to one on GitHub, and get a report with the severity, the exact line, a plain-words explanation and a suggested fix for each problem.

The tool does not ask an AI model to "find security bugs" from memory. For every piece of your code it first looks up the most relevant entries in a small knowledge base of security weaknesses (each mapped to a CWE and an OWASP Top 10:2025 category). The model may only report what matches those entries, and every finding is checked against your real code before it is shown.

<p align="center">
  <img src="docs/screenshots/home.png" alt="Home screen with the paste box" width="48%">
  <img src="docs/screenshots/report.png" alt="Report with severity counts and one SQL injection finding" width="48%">
</p>

## Table of Contents

- [Features](#features)
- [How It Works](#how-it-works)
- [The Knowledge Base](#the-knowledge-base)
- [Security and Privacy](#security-and-privacy)
- [Evaluation](#evaluation)
- [Known Limitations](#known-limitations)
- [Background](#background)
- [Install](#install)
- [Usage](#usage)
- [Tests and Evaluation Scripts](#tests-and-evaluation-scripts)
- [Deployment](#deployment)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Environment Variables](#environment-variables)
- [API](#api)
- [Maintainers](#maintainers)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Two ways to give code:** paste it, or paste a link to one file in a public GitHub repository (`.py`, `.js`, `.jsx`, `.mjs`, `.cjs`).
- **A clear report:** severity (Critical, High, Medium, Low), the exact line, the weakness name with its CWE and OWASP category, what is wrong, and how to fix it.
- **Severity colours with a written label,** so the meaning never depends on colour alone.
- **Big files are reviewed piece by piece.** If a piece fails, the report says which line ranges were not checked instead of pretending they were clean.
- **Export:** download the report as Markdown, or save it as a PDF through the browser's print dialog.
- **No account needed.** Scan history is kept in your own browser.
- **Findings are verified** against the retrieved knowledge-base entry and your actual code before you see them.

## How It Works

```mermaid
flowchart LR
    A[Pasted code or GitHub file link] --> B[Split into pieces]
    B --> C[Embed each piece]
    C --> D[Find the 3 closest cards in ChromaDB]
    D --> E[Gemini reviews the piece using only those cards]
    E --> F[Verify card, line number, duplicates]
    F --> G[Report: severity, line, explanation, fix]
```

1. **Input.** Code is limited to 10,000 characters per scan. For a GitHub link, the backend downloads the file itself, only from `github.com` and `raw.githubusercontent.com`.
2. **Split.** A file of 30 lines or fewer stays whole. Python is cut at top-level functions and classes (using the `ast` module). Other code is cut at blank lines where the curly braces balance. Small pieces are packed together up to about 30 lines, with at most 20 pieces per scan.
3. **Retrieve.** Each piece is turned into an embedding (`gemini-embedding-001`) and the 3 closest cards are fetched from ChromaDB. Only these 3 cards are sent to the model, never the whole knowledge base.
4. **Review.** `gemini-3.1-flash-lite` receives the line-numbered piece and the 3 cards, and returns findings in a fixed structure (a Pydantic schema). It is told to report only what matches a retrieved card.
5. **Verify.** Findings that cite a card that was not retrieved are dropped. Each reported line number is checked against the real code: it is corrected, or the finding is dropped if the quoted text does not exist. Duplicates are merged. Name, CWE and OWASP category come from the card, not from the model.
6. **Report.** Findings are sorted by severity and counted. Temporary Gemini errors are retried with growing waits.

## The Knowledge Base

Ten cards, one per weakness type. Each card holds a description, red-flag code patterns, a bad example, a fix, and CWE and OWASP Top 10:2025 references. Only the name and description, the red flags and the bad example are embedded for searching. The fix and the metadata are not.

- SQL injection
- Cross-site scripting (XSS)
- OS command injection
- Hardcoded secrets
- Insecure password storage
- Path traversal
- Broken access control (IDOR)
- Code injection through `eval`
- Unsafe deserialization (Python only)
- Server-side request forgery (SSRF)

The tool only knows these ten. A report with no findings does **not** prove the code is safe.

## Security and Privacy

- **Prompt injection.** Code you paste is sent to a language model, so the code itself can contain text that tries to instruct the model. This tool is vulnerable to that. It has defences (structured output, findings must cite a retrieved card, line numbers and quoted text are checked against your real code), but they are not a guarantee.
- **Your code goes to Google.** It is sent to the Gemini API. On the free tier, Google may use submitted data to improve its products. Do not paste code that contains live passwords or keys.
- **The AI can be wrong or incomplete.** Verify each finding yourself before you act on it.
- **GitHub links are fetched defensively.** Only two exact hostnames are allowed, only the listed file extensions, and every request has a timeout. This is the defence against SSRF (tricking the server into calling internal addresses).
- **Limits protect the free quota.** Scans have a size limit, and requests are rate-limited per visitor.
- **No database.** Scan history lives in your browser's local storage. The server only stores the knowledge-base cards.
- **CORS allowlist.** The backend only accepts browser requests from the addresses in `ALLOWED_ORIGINS`.
- **Secrets stay out of Git.** The Gemini key is read from an environment variable, and `.env` is in `.gitignore`.

## Evaluation

Measured on my own test set in December 2026. These numbers say how it behaved on easy cases, not how it will do on any code you throw at it.

| Check | Result |
| --- | --- |
| Card search: correct card in the top 3, on 10 short snippets written to match one card each | 10 of 10 |
| Full pipeline: correct card and correct line, same 10 snippets | 10 of 10 |
| False alarms on 6 safe snippets | 0 of 6 |
| Offline unit checks (`test_offline.py`) | 16 of 16 |
| Prompt-injection attacks tried | 1 tried, 1 failed to fool it (one attack is not proof) |

## Known Limitations

- **Retrieval can miss on big files.** In a 120-line Flask test file, hardcoded secrets sat inside a piece full of imports and database helpers. Card search ranked the hardcoded-secrets card 4th, so only the top 3 reached the model and the secrets were not reported. Searching with just the secret lines ranks it first, so the card text is fine and the cause is dilution. Improving this while keeping retrieval selective is in progress.
- **Only ten weakness types.** Things like predictable password-reset tokens, debug mode left on, CSRF and missing login rate limits have no card yet.
- **Free-tier quota is shared by all visitors.** If the daily limit is used up, scans fail until it resets.
- **A sleeping server.** On Render's free plan the backend sleeps after 15 minutes without visitors, so the first request can take about a minute.
- **Python and JavaScript only.**

## Background

I built this to learn two things at once: how a RAG pipeline works when you write every step yourself, and how common web vulnerabilities work. A few of the design choices:

- **Retrieval stays selective.** Sending all ten cards on every scan would work for ten cards, but would not scale and would hide the retrieval step this project is meant to show.
- **Verify, don't trust.** A language model can invent a line number or a weakness. So the model's output is treated as a claim to check, not as the answer.
- **Cards over free-form knowledge.** One card per weakness, written and checked against official OWASP and MITRE sources, keeps findings consistent and traceable.
- **No login, no database.** Pasting code and getting a report should not need an account.

## Install

Developed and deployed on Python 3.14. The commands below are for Windows PowerShell. On macOS or Linux, use `source .venv/bin/activate` instead of the activation line.

You need a Gemini API key from [Google AI Studio](https://aistudio.google.com/).

**Backend**

```powershell
# from the project root
python -m venv .venv
.\.venv\Scripts\Activate.ps1

cd backend
pip install -r requirements.txt
```

Create `backend/.env` with one line (never commit this file):

```
GOOGLE_API_KEY=your-key-here
```

Build the knowledge base once. This embeds the ten cards into ChromaDB (`backend/chroma_db`, which is git-ignored):

```powershell
python build_kb.py
```

**Frontend**

```powershell
cd frontend
npm install
```

## Usage

Run both halves in separate terminals. Run backend scripts from inside the `backend` folder, because the relative paths and imports expect it.

Backend (from `backend/`):

```powershell
uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`, with interactive docs at `/docs`.

Frontend (from `frontend/`):

```powershell
npm run dev
```

Open `http://localhost:5173`. Use `localhost`, not `127.0.0.1`, because the backend's default CORS allowlist only contains `localhost`.

Paste code or a GitHub file link, then press **Review code**. **View a sample report** shows an example without calling the API.

## Tests and Evaluation Scripts

Run these from `backend/` with the virtual environment active.

| Script | What it does | Calls Gemini? |
| --- | --- | --- |
| `test_offline.py`, `test_verify.py` | Checks the verification and helper logic | No |
| `evaluate_retrieval.py` | Does card search find the right card in the top 3? (uses `test_snippets.py`) | Embeddings only |
| `evaluate_pipeline.py` | Runs the full pipeline and compares card and line with the expected ones | Yes |
| `evaluate_safe.py` | False-alarm check on safe code (uses `safe_snippets.py`) | Yes |
| `test_injection.py` | Tries a prompt-injection attack | Yes |

Scripts that call Gemini use your free-tier quota.

## Deployment

- **Frontend:** Vercel (free Hobby plan). Root directory `frontend`, Vite preset, and the environment variable `VITE_API_URL` set to the backend address. Vite bakes `VITE_` variables into the build, so changing one means redeploying.
- **Backend:** Render (free web service). Root directory `backend`.
  - Build command: `pip install -r requirements.txt`
  - Start command: `python build_kb.py && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - Environment variables: `GOOGLE_API_KEY`, `ALLOWED_ORIGINS` (the exact frontend address, with no `/` at the end) and optionally `PYTHON_VERSION`.
- **Why the start command rebuilds the knowledge base:** Render's free plan has an ephemeral disk, so files created while running are wiped on every restart or wake-up. `chroma_db` is not in Git, so it is rebuilt each time the server starts.

## Architecture

Backend (`backend/app`, FastAPI + LangChain + ChromaDB):

- `main.py` has the three routes and the CORS setup.
- `pipeline.py` is the RAG pipeline: line numbering, card retrieval, the prompt, the Gemini call, and all verification steps.
- `splitter.py` cuts big files into pieces.
- `rag_setup.py` creates the embeddings and the ChromaDB store in one place.
- `config.py` holds every tunable number, so limits never have to be hunted down in the code.

Frontend (`frontend/src`, React + Vite + Tailwind):

- `App.jsx` switches between the form, the report and the history, and makes the request.
- `components/ScanForm.jsx` collects input only. The request itself is made by `App.jsx`.
- `components/ReportView.jsx` and `FindingItem.jsx` render a report. A report opened from the history looks the same as a fresh one.
- `history.js` keeps past scans in the browser.
- Fonts: Anton for headlines, IBM Plex Sans and IBM Plex Mono for text and code.

## Project Structure

```
security-rag-project/
├── backend/
│   ├── app/
│   │   ├── main.py            # routes, CORS
│   │   ├── pipeline.py        # retrieve, review, verify
│   │   ├── splitter.py        # splits big files into pieces
│   │   ├── rag_setup.py       # embeddings and ChromaDB store
│   │   ├── schemas.py         # structure of the model's answer
│   │   ├── api_models.py      # request and response models
│   │   ├── service.py         # runs one review request
│   │   ├── github_fetch.py    # safe GitHub file download
│   │   ├── rate_limit.py      # per-visitor limit
│   │   ├── exporter.py        # Markdown export
│   │   ├── errors.py
│   │   └── config.py          # all tunable numbers
│   ├── knowledge_base/        # the ten reference cards
│   ├── build_kb.py            # embeds the cards into ChromaDB
│   ├── evaluate_*.py, test_*.py, safe_snippets.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # ScanForm, ReportView, FindingItem, ...
│   │   ├── App.jsx, api.js, config.js, history.js, utils.js
│   │   └── index.css          # colour theme
│   ├── index.html
│   └── vite.config.js
└── docs/screenshots/
```

## Environment Variables

| Variable | Where | Required | Description |
| --- | --- | --- | --- |
| `GOOGLE_API_KEY` | backend | Yes | Gemini API key. Never commit it. |
| `ALLOWED_ORIGINS` | backend | In production | Frontend addresses allowed to call the API, separated by commas, with no `/` at the end. Defaults to `http://localhost:5173`. |
| `PYTHON_VERSION` | Render | No | Pins the Python version on Render. |
| `VITE_API_URL` | frontend | In production | Backend address. Defaults to `http://127.0.0.1:8000`. |

Limits you can tune in `backend/app/config.py`: `MAX_CODE_CHARS` (10,000), `MAX_CHUNK_LINES` (30), `MAX_CHUNKS` (20) and the retry settings. `MAX_CODE_CHARS` also exists in `frontend/src/config.js` and the two must match.

## API

Base URL: `http://127.0.0.1:8000` locally. No login is needed.

- `GET /api/health` returns `{"status": "ok"}`.
- `POST /api/review` takes `{ "code": "..." }` or `{ "github_url": "..." }` and returns a report: counts per severity, a list of findings (severity, weakness, CWE, OWASP category, line, explanation, fix) and a list of line ranges that could not be reviewed.
- `POST /api/export/markdown` takes a report and returns it as Markdown text.

Errors: `413` when the code is too large or splits into too many pieces, `429` when you have scanned too often in a short time.

## Maintainers

[@Aryaman-Singh0912](https://github.com/Aryaman-Singh0912)

## Contributing

Questions and bug reports: please open an issue. If you find a security problem in the tool itself, open an issue without posting exploit details.

## License

No license has been chosen for this project yet. All rights reserved by the repository owner.

(c) Aryaman-Singh0912
