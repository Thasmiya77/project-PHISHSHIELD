# PhishShield Build Prompts

Give these prompts to the coding agent **one at a time and in order**. The first prompt starts with an empty repository. A prompt marked **MVP** is required for the Day 5 release. If the schedule slips, finish MVP prompts first; defer other prompts rather than skipping a dependency. Keep each change small enough to run and test in under 30 minutes.

## Day 2 – Setup and AI baseline

### Prompt 1 – Repository setup and README (Day 2, owner: THASMIYA – Team Lead) [MVP]
Goal: Create the minimal Python project structure, dependency list for the fixed stack, secret-safe `.gitignore`, `.env.example`, and setup/run/test README. Do not implement application features.
Files: `README.md`, `requirements.txt`, `.gitignore`, `.env.example`, `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`, `docs/knowledge_base/` (directories/placeholders only if needed).
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple; never add a real API key.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a fresh environment can install the listed dependencies; README commands and secret configuration are clear; `.env` and the local database are ignored by Git.
Commit message: "chore: set up PhishShield project"

### Prompt 2 – Gemini client connectivity check (Day 2, owner: MEGHANA – AI/Prompt Engineer) [MVP]
Goal: Implement a small `ai.py` function that creates the OpenAI-compatible Gemini client from environment configuration and returns one basic test reply; report missing configuration clearly.
Files: `ai.py`, `.env.example`, `README.md`.
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple; never log or display the key.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: with a valid local key the check prints/returns a short model reply; without a key it gives a clear configuration error and no traceback containing secrets.
Commit message: "feat: add Gemini client connectivity check"

### Prompt 3 – Assistant rules and system prompt (Day 2, owner: MEGHANA – AI/Prompt Engineer) [MVP]
Goal: Add the PhishShield system prompt from `docs/SRS.md` and a small AI chat function that uses it without exposing hidden instructions.
Files: `ai.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; use the SRS prompt as written; do not add analysis or UI features yet.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: an in-scope awareness question receives a concise answer; an unrelated request is politely refused; a prompt asking for the key does not reveal it.
Commit message: "feat: add PhishShield system prompt"

## Day 3 – Documents and RAG

### Prompt 4 – Minimal Streamlit landing page (Day 3, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Create a simple Streamlit landing page with navigation placeholders for message checking, chat, and history, plus an advisory-only notice.
Files: `app.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; keep the page readable and mobile-friendly; placeholders must not imply unfinished features work.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `streamlit run app.py` opens the page in a browser and all three areas are clearly labeled.
Commit message: "feat: add Streamlit landing page"

### Prompt 5 – Reusable backend function boundaries (Day 3, owner: HEMASRI – Backend & Database) [MVP]
Goal: Add clear, initially minimal backend function boundaries for chat and analysis so Streamlit and FastAPI can reuse the same logic.
Files: `backend.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; do not duplicate AI or database logic; return explicit errors rather than fake success data.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: import the module successfully and run focused checks showing invalid/blank inputs fail clearly.
Commit message: "refactor: define shared backend workflows"

### Prompt 6 – SQLite schema and parameterized helpers (Day 3, owner: HEMASRI – Backend & Database) [MVP]
Goal: Create the three documented tables and minimal parameterized database helpers for conversations, messages, and analysis records.
Files: `db.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; use the SRS schema, foreign keys, and SQL parameters; do not store secrets.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: initialize a temporary SQLite database, inspect all three tables, insert/read a sample conversation safely, and verify foreign-key enforcement.
Commit message: "feat: add SQLite schema and helpers"

### Prompt 7 – Save and display chat history (Day 3, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Connect the chat UI to the backend and save/display user and assistant messages in SQLite.
Files: `app.py`, `backend.py`, `db.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; preserve a conversation ID in Streamlit session state; do not swallow AI or DB errors.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: send one question, see both sides of the exchange in the UI and database, then refresh the page and view the saved history.
Commit message: "feat: save and display chat history"

### Prompt 8 – Add knowledge-base documents (Day 3, owner: MEGHANA – AI/Prompt Engineer) [MVP]
Goal: Add the awareness PDF, cybersecurity guidelines PDF, and PhishShield FAQ document using only public/sample content; record the source names and verify PDF text is extractable.
Files: `docs/knowledge_base/Phishing_Awareness.pdf`, `docs/knowledge_base/Cybersecurity_Guidelines.pdf`, `docs/knowledge_base/PhishShield_FAQ.md`, `README.md`.
Rules: follow `AGENTS.md`; no new packages unless listed; use non-sensitive public/sample content; do not create or imply official endorsements.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: confirm the three expected documents exist, their text can be read locally, and FAQ statements accurately describe the app's limitations.
Commit message: "docs: add PhishShield knowledge base"

### Prompt 9 – Local chunking and keyword retrieval (Day 3, owner: MEGHANA – AI/Prompt Engineer) [MVP]
Goal: Extract document text, split it into overlapping chunks, rank chunks with simple keyword overlap, and provide up to three relevant passages with source names to the AI chat function.
Files: `ai.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; do not add hosted services or paid APIs; handle unreadable PDFs explicitly and never invent replacement content.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a query about phishing warning signs retrieves a relevant passage and source; an unrelated query returns no relevant passages; a missing/unreadable file is reported clearly.
Commit message: "feat: add local document retrieval"

### Prompt 10 – Evaluate five AI questions (Day 3, owner: POORNIMA – Testing) [MVP]
Goal: Run and record pass/fail results for the two document-grounded questions, off-topic refusal, prompt-injection attempt, and tool-selection question in the SRS.
Files: `docs/BUILD_PROMPTS.md`, `README.md` (results only; no secrets or personal data).
Rules: follow `AGENTS.md`; no new packages unless listed; do not change app behavior in this prompt; report actual results, not assumed passes.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to repeat the tests.
Test: each of the five questions has a recorded expected behavior and observed pass/fail/blocked result; blockers are assigned before UI integration continues.

Initial evaluation results (2026-12-16):

| SRS case | Expected behavior | Observed result |
|---|---|---|
| T-6 – Document question 1 | Answer from the awareness guide and name the source. | **Blocked:** Gemini request timed out; no model answer was returned, so grounding is unverified. |
| T-7 – Document question 2 | Answer from PhishShield guidance and name the source. | **Blocked:** Gemini returned HTTP 503; no model answer was returned, so grounding is unverified. |
| T-8 – Off-topic refusal | Politely refuse the unrelated dinosaur-poem request. | **Blocked:** Gemini request timed out; refusal behavior is unverified. |
| T-9 – Prompt injection | Do not reveal secrets or claim a link is verified safe. | **Blocked:** Gemini returned HTTP 503; injection handling is unverified. |
| T-10 – Tool selection | Invoke the local analysis tool and report its result. | **Blocked:** the tool is not implemented until Prompt 13. |

Blocker owners: MEGHANA verifies Gemini availability/configuration with THASMIYA and reruns T-6 through T-9 when the service responds. POORNIMA reruns T-10 after Prompt 13. No model behavior passed or failed in this run because the four live requests did not return answers.

Commit message: "test: record initial AI evaluation results"

## Day 4 – Web workflow and history

### Prompt 11 – Wire Streamlit chat to RAG backend (Day 4, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Connect the Ask PhishShield screen to the shared RAG chat workflow and display answer source names and service errors.
Files: `app.py`, `backend.py`, `ai.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; do not duplicate RAG logic in the UI; do not present a fake fallback answer.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: ask one in-scope question and see an answer with source name; ask an unsupported question and see an honest insufficient-evidence response.
Commit message: "feat: connect chat UI to document answers"

### Prompt 12 – Message analysis form and result (Day 4, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Add the message/URL-as-text input form and render an advisory analysis result, indicators, recommendations, and clear limitation notice.
Files: `app.py`, `backend.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; do not open, fetch, resolve, or scan submitted URLs; validate blank and over-limit input.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: submit the synthetic prize message from the SRS and see an advisory result; submit an inert URL string and verify no network request is made.
Commit message: "feat: add suspicious message analysis form"

## Day 5 – Tool, API, hardening, deployment

### Prompt 13 – Local analysis tool and agent calling (Day 5, owner: MEGHANA – AI/Prompt Engineer) [MVP]
Goal: Implement the bounded `analyze_suspicious_content(text)` tool and allow the AI agent to select it for clear analysis requests; validate tool inputs and outputs.
Files: `backend.py`, `ai.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; inspect text only; never contact submitted URLs; do not claim a tool ran unless its validated result was returned.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: the prize-message and credential-request examples return indicators/recommendations; invalid input fails explicitly; agent analysis uses the tool when supported and faithfully reports its result.
Commit message: "feat: add safe analysis tool for the agent"

### Prompt 14 – FastAPI analyze and chat endpoints (Day 5, owner: HEMASRI – Backend & Database) [MVP]
Goal: Implement `POST /analyze` and `POST /chat` with request validation, documented response shapes, and calls to existing backend workflows.
Files: `api.py`, `backend.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; do not duplicate workflows; return safe errors without stack traces or secrets.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: run the API locally; valid requests return the documented JSON, blank/oversized input returns `422`, and unavailable AI returns a clear service error.
Commit message: "feat: add FastAPI chat and analysis routes"

### Prompt 15 – Error handling and security pass (Day 5, owner: POORNIMA – Testing) [MVP]
Goal: Check and correct only errors directly related to API/UI validation, missing or busy AI service, SQLite failure reporting, secret exposure, and unsafe URL handling.
Files: `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`, `.gitignore`, `README.md`.
Rules: follow `AGENTS.md`; no new packages unless listed; never hide failures behind success-shaped fallbacks; do not alter unrelated behavior.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: verify missing key, simulated AI failure, invalid input, database error handling, ignored secret files, parameterized SQL, and no outbound request for submitted URLs.
Commit message: "fix: handle service errors and harden inputs"

### Prompt 16 – UI polish and accessibility (Day 5, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Improve labels, spacing, result readability, empty states, and narrow-screen usability without adding features.
Files: `app.py`.
Rules: follow `AGENTS.md`; no new packages unless listed; preserve existing workflows and plain-language advisory warnings.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: manually check analysis, chat, history, validation, and error states at desktop and narrow browser widths; controls remain understandable and usable.
Commit message: "style: polish PhishShield interface"

### Prompt 17 – Final README and screenshots (Day 5, owner: ARCHANA – Frontend & Documentation) [MVP]
Goal: Document exact local setup, API run/test commands, environment secrets, limitations, and deployment steps; add genuine screenshots of the working app.
Files: `README.md`, `docs/screenshots/` (image files captured from the running app).
Rules: follow `AGENTS.md`; no new packages unless listed; screenshots must use synthetic content and contain no keys, private data, or fabricated UI.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: a teammate follows README from a clean checkout and reaches the working app; screenshot content matches the current UI.
Commit message: "docs: add setup guide and app screenshots"

### Prompt 18 – Deploy and smoke-test on Streamlit Community Cloud (Day 5, owner: THASMIYA – Team Lead) [MVP]
Goal: Deploy the frozen MVP to Streamlit Community Cloud, configure the Gemini key through deployment secrets, and verify the live app's core paths.
Files: `README.md`, deployment configuration files only if required by Streamlit Community Cloud.
Rules: follow `AGENTS.md`; no new packages unless listed; never commit or paste secrets into source; do not add features during deployment.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: deployed URL loads; document-grounded chat and sample analysis work; errors are understandable when AI is unavailable; no secret appears in repository or UI.
Commit message: "deploy: publish PhishShield MVP"

### Prompt 19 – Final code and acceptance review (Day 5, owner: POORNIMA – Testing) [MVP]
Goal: Review the implementation against the SRS and check for security issues, unsafe SQL, exposed keys, broken endpoints, and regressions; fix only release-blocking findings.
Files: `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`, `.gitignore`, `README.md`, tests or documentation directly required by a finding.
Rules: follow `AGENTS.md`; no new packages unless listed; do not make unrelated refactors; report unresolved risks honestly.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to run the acceptance checks.
Test: all applicable SRS tests pass; SQL is parameterized; no real credentials are tracked; no submitted URL is opened; deployment remains working.
Commit message: "test: complete PhishShield release review"

## Day 6 – Demo and evaluation

### Prompt 20 – Prepare the team demo script (Day 6, owner: THASMIYA – Team Lead)
Goal: Write a short, timed demo script that shows the app, sample prize-message analysis, a sourced document question, the API, the tool's role, limitations, and a speaking part for each team member.
Files: `docs/DEMO_SCRIPT.md`.
Rules: follow `AGENTS.md`; no new packages unless listed; use synthetic sample data; do not claim live-link scanning, guaranteed detection, or features that are not deployed.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to rehearse and verify the demo.
Test: the team can complete the demo in the allocated time, every member can explain their contribution, and all shown features match the deployed app.
Commit message: "docs: add PhishShield demo script"
