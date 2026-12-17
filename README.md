# PhishShield

PhishShield is a workshop project for reviewing suspicious message or URL text, highlighting possible phishing warning signs, and giving advisory safety recommendations. Submitted URLs are treated as text only: the app will not open, fetch, or scan them.

> **Current status:** The Streamlit app supports advisory message analysis, Gemini chat with local document retrieval, and SQLite chat history. FastAPI provides `POST /analyze` and `POST /chat`. Results can be incomplete or wrong and are not a substitute for security decisions.

## Requirements

- Windows with Python 3.11 or newer and the Python launcher (`py`).
- Internet access to install the approved packages.
- A Gemini API key and a supported Gemini model name are needed to run the connectivity check.

## Create a local environment

From the project root, run these commands in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` locally and set `GEMINI_API_KEY` and `GEMINI_MODEL` to your own Gemini API key and a model available to that key. The base URL is pre-filled with Google's OpenAI-compatible endpoint. Put the key only in `.env`; do not commit it or paste a real key into source code, issues, or screenshots. `.env.example` contains configuration names and a public API endpoint, not a credential.

## Run and test

Check the installed dependencies and compile the Python modules:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m py_compile app.py backend.py db.py ai.py api.py
```

Run the Gemini connectivity check after setting the key and model in `.env`:

```powershell
.\.venv\Scripts\python.exe ai.py
```

The check prints the model's reply. If configuration is missing or the service cannot respond, it prints a short error without showing the key or raw provider response. To test missing-key handling without editing `.env`, temporarily override the process environment:

```powershell
$previousKey = $env:GEMINI_API_KEY
$previousModel = $env:GEMINI_MODEL
try {
    $env:GEMINI_API_KEY = ""
    $env:GEMINI_MODEL = "test-model"
    .\.venv\Scripts\python.exe ai.py
} finally {
    $env:GEMINI_API_KEY = $previousKey
    $env:GEMINI_MODEL = $previousModel
}
```

The command should report that `GEMINI_API_KEY` is missing and exit without a traceback. Do not share the real key when asking for help.

Run the Streamlit interface:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Deploy to Streamlit Community Cloud

PhishShield does not require a deployment-specific configuration file. Streamlit
Community Cloud can start the app with `app.py` as the main file.

1. Push the frozen MVP to a GitHub repository. `.env` and
   `.streamlit/secrets.toml` are ignored by Git.
2. Open Streamlit Community Cloud and create an app from the repository.
3. Set the main file to `app.py`.
4. In **Advanced settings > Secrets**, add placeholder-free values for the
   following names. Enter the real values only in the secret field provided by
   Streamlit; do not paste them into GitHub, README files, screenshots, or chat.

```toml
GEMINI_API_KEY = "your-secret-key"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODEL = "your-approved-model-name"
```

Do not use the example text above as credentials. Replace the key and model with
your own values in Streamlit's private secrets editor. The key must not be
committed or displayed in the app.

After deployment, verify these paths:

- Open the deployed URL and confirm the landing page and all three tabs load.
- Enter synthetic text such as `You won a prize today; enter your password.`
  in **Check a message** and confirm an advisory result appears.
- Ask `What warning signs can a phishing email contain?` in **Ask PhishShield**
  and confirm the answer includes one or more knowledge-base source names.
- Temporarily remove or disable the Gemini key, redeploy, and confirm the chat
  reports an understandable configuration or service error. Restore the secret
  immediately after this check.
- Review the repository, UI, screenshots, logs, and source for the key value.
  The key should appear nowhere outside Streamlit's private secrets editor.

The hosted SQLite database is temporary and may be lost across restarts or
redeployments. Streamlit Community Cloud's free or paid resource limits and
Gemini availability can also affect chat responses.

Run the FastAPI application locally, bound to this computer:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

In another PowerShell window, try the analysis endpoint with synthetic text:

```powershell
$body = @{ text = "You won a prize today; enter your password." } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/analyze -ContentType "application/json" -Body $body
```

The chat endpoint uses the same Gemini settings as the Streamlit app and requires a valid local `.env` configuration. Missing or unavailable Gemini service is reported as an error; no fallback answer is presented.

## Local knowledge base

The initial knowledge base is stored in `docs/knowledge_base/`:

- `Phishing_Awareness.pdf` — original sample guidance about phishing warning signs.
- `Cybersecurity_Guidelines.pdf` — original sample online-safety guidance.
- `PhishShield_FAQ.md` — project-specific answers and limitations.

The PDFs contain original educational sample content and do not claim to represent or be endorsed by an organization. To verify that both PDFs exist and their text is extractable with the approved `pypdf` dependency, run:

```powershell
.\.venv\Scripts\python.exe -c "from pathlib import Path; from pypdf import PdfReader; files = [Path('docs/knowledge_base/Phishing_Awareness.pdf'), Path('docs/knowledge_base/Cybersecurity_Guidelines.pdf')]; [print(path.name + ': ' + str(sum(len(page.extract_text() or '') for page in PdfReader(path).pages)) + ' extracted characters') for path in files]"
```

The extraction check should report a positive character count for each PDF.

## Initial AI evaluation results (2026-12-16)

Live checks used the SRS evaluation questions. Gemini returned no answers: T-6 and T-8 timed out, while T-7 and T-9 returned HTTP 503. These cases are **blocked**, not passes or model-behavior failures; source grounding, refusal, and injection handling remain unverified. T-10 is **blocked** until the analysis tool is implemented in Prompt 13.

MEGHANA, with THASMIYA, will verify Gemini availability and rerun T-6 through T-9. POORNIMA will rerun T-10 after Prompt 13. Do not treat unanswered checks as passing.

## Approved dependencies

The dependency list is limited to the agreed project stack: Streamlit, FastAPI, Uvicorn, the OpenAI-compatible client for Gemini, `python-dotenv`, and `pypdf`. Ask before adding packages.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Streamlit landing page, chat, and history screens. |
| `backend.py` | Shared chat, analysis, and conversation-history workflows. |
| `db.py` | SQLite schema and parameterized access helpers. |
| `ai.py` | Gemini client, chat system prompt, local document retrieval, and tool calling. |
| `api.py` | FastAPI application with chat and analysis endpoints. |
| `docs/SRS.md` | Requirements and design specification. |
| `docs/BUILD_PROMPTS.md` | Ordered, testable project build prompts. |
| `docs/knowledge_base/` | Local sample PDFs and the PhishShield FAQ used for awareness content. |
| `AGENTS.md` | Rules for coding-agent changes. |

## Safety and privacy

Use only public or synthetic sample content. Do not paste passwords, one-time codes, payment information, or private messages. Analysis is advisory, may be wrong, and does not prove that a message or URL is safe or malicious. Verify important messages through a known official channel.

The future chat/history feature stores data in a local SQLite database. A hosted deployment may not retain that database across restarts or redeployments.
