# DevPilot AI v1.1

A local-first Python debugging workbench that turns a bug report into a structured diagnosis, proposed repair, test suite and human-reviewed result. Built to demonstrate clear, practical agentic AI engineering without document uploading or a vector database.

**Python · LangGraph · LangChain · Groq · FastAPI · Streamlit · SQLite**

## What it does

- Five specialized LangGraph nodes: Planner, Analyzer, Fixer, Tester, Reviewer.
- Python AST-based static diagnostics, structured Pydantic responses and unified code diffs.
- Built-in offline exercises for division by zero, an off-by-one loop and a mutable default.
- Optional live Groq inference for custom code, with explicit cloud consent.
- Optional constrained Docker execution of proposed assertion tests.
- At most two repair attempts in live mode when verification fails. The test suite is reused on retries.
- Streaming progress, a direct corrected-code panel with native clipboard copy, Explain fix, downloadable code, and load-into-editor.
- User-requested follow-up repairs incorporate reviewer feedback and the previous proposed patch; each repair is saved separately with a link to its parent session.
- Never modifies your original file automatically.

## Quick start (Linux / macOS)

Requirements: Python 3.12, Bash, and internet access for installing packages. [uv](https://docs.astral.sh/uv/) is optional. Docker and an AI key are **not** required for offline demo mode.

1. Extract the ZIP and open a terminal inside the DevPilot-AI folder.
2. Start both services:

```bash
bash run.sh
```

Open **http://localhost:8501**. Swagger API docs are at http://127.0.0.1:8000/docs. Use the default **Offline demo** mode, choose a sample, and click **Run investigation**. Read the diagnosis and proposed corrected code directly on the report. Copy from the code block, download the exact Python file, or load it into the editor. Open Explain fix to view the reasoning. Code diff, Tests and Agent trace remain below. Without Docker execution, tests display **Skipped** rather than a fabricated pass.

If using fish shell, the command above works without activating a virtual environment. Ctrl+C stops the launcher.

### Manual startup

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In another terminal in the same folder:

```bash
.venv/bin/python -m streamlit run frontend/app.py
```

For Windows: use WSL2 to follow the Bash commands. Alternatively, use `.venv\Scripts\python.exe` in two terminals after creating a venv and installing requirements. The optional output-limited Docker runner is intended for Linux/macOS or WSL, not native Windows.

### Terminal-only example

```bash
.venv/bin/python main.py
.venv/bin/python main.py --file examples/average_bug.py --problem "average([]) raises ZeroDivisionError. Return None for an empty list."
```

## Enable real AI (Groq)

1. Copy the template: `cp .env.example .env`.
2. Open .env locally and set GROQ_API_KEY to your own key. Never commit or share .env.
3. Restart the app. The sidebar should show Groq configured.
4. Select **Live Groq**, confirm that code may be sent to the provider, and enter your code and expected behavior.

### Follow-up repairs

After reviewing a repair, open the suggested follow-up section. Adjust the refinement instruction if desired (e.g., “Keep the numeric return contract and do not print.”). With Live Groq enabled and consent checked, click **Generate follow-up fix**.

The backend loads the saved prior proposal, retains your original task requirement, passes bounded reviewer notes as context and starts the same five-agent graph. The new report compares changes against the prior proposal, records its parent ID, and leaves previous reports intact. Each run has the same bounded retry policy. Copying, downloading and loading into the editor do not call Groq. A follow-up does.

The default model is openai/gpt-oss-120b. Set GROQ_MODEL to a Groq model available to your account that supports JSON responses if needed. One provider call per agent on the first pass means up to five requests; retries can add up to two more agent calls. Provider errors are surfaced, never hidden by an offline response.

**Privacy:** live mode transmits the submitted source, issue, selected generated content and relevant test output to Groq. Remove real credentials or confidential information from code before submission. The application does not provide automatic secret redaction.

## Enable Docker testing (optional)

Install Docker on your own local system and ensure its daemon is running. Pull the official Python image:

```bash
docker pull python:3.12-slim
```

Enable **Run tests in restricted Docker** before running an investigation. Docker uses a read-only temporary workspace containing only the proposed code and test files, disabled networking, dropped capabilities, non-root user, resource and output limits, and a 12-second execution timeout. The original project directories and .env are not mounted.

The container runner uses plain Python assertions rather than installing pytest inside the sandbox image. Pytest is used separately for development tests.

**Do not run untrusted workloads on a shared or sensitive host.** Containers are a defense-in-depth mechanism, not a perfect security boundary. Do not mount the Docker socket into a public application. There is deliberately no host-execution fallback.

If Docker is unavailable, the application reports **Unavailable** and continues static review. A successful test process means the generated assertion script exited successfully—not that the repair is correct, complete, or secure. Independently review tests and code.

## Architecture

```mermaid
flowchart TD
    A[Streamlit workspace] --> B[FastAPI streaming API]
    B --> C[LangGraph state]
    C --> D[Planner]
    D --> E[Analyzer + AST]
    E --> F[Fixer]
    F --> G[Tester]
    G --> H[Reviewer]
    H --> I{Failed verification and retry available?}
    I -- Yes, live mode only --> F
    I -- No --> J[Report and code diff]
    G --> K[Optional restricted Docker]
    J --> L[SQLite session history]
    J --> A
```

The task-specific agents use an explicit StateGraph rather than an open-ended autonomous agent loop. The Tester invokes a fixed verification tool; it does not grant the LLM arbitrary shell access.

## Study the code in this order

| File | Responsibility |
|---|---|
| core/config.py | Environment settings and limits |
| core/schemas.py | Pydantic request and structured agent outputs |
| core/examples.py | Offline demo code and sample requirements |
| core/llm.py | LangChain prompt, Groq REST call, output parser |
| prompts/ | One simple prompt module per agent |
| tools/syntax_checker.py | Parse Python without executing it |
| tools/code_analyzer.py | Small AST-based diagnostics |
| tools/code_diff.py | Compare original and proposed source |
| tools/sandbox.py | Restricted Docker execution |
| tools/test_runner.py | Static checks and execution decision |
| agents/ | Each agent's single responsibility |
| graph/state.py | Typed shared workflow state |
| graph/nodes.py | Agent function imports |
| graph/edges.py | Bounded conditional retry |
| graph/workflow.py | Compile and execute the LangGraph graph |
| core/memory.py | SQLite report history |
| backend/routes.py | REST API and streaming event transport |
| backend/main.py | FastAPI application |
| frontend/api_client.py | Streamlit HTTP requests |
| frontend/styles.py | UI theme and components |
| frontend/report.py | Direct code recommendation, explanation, review and follow-up controls |
| frontend/app.py | Workspace, history and streaming progress |
| core/followup.py | Prepare an explicitly requested new repair from a saved report |
| main.py | CLI debugging example |
| run.sh | One-command local launcher |

Open [docs/LEARNING_GUIDE.md](docs/LEARNING_GUIDE.md) for a beginner-readable walkthrough and [docs/PORTFOLIO.md](docs/PORTFOLIO.md) for interview and CV material.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Runtime readiness |
| POST | /api/debug | Run and return a complete investigation |
| POST | /api/debug/stream | Stream NDJSON progress and the saved report |
| GET | /api/sessions | Recent debugging history |
| GET | /api/sessions/{id} | Read a saved report |
| POST | /api/sessions/{id}/followup/stream | Run a new consented live repair from a saved proposal |
| DELETE | /api/sessions/{id} | Delete a local report |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/debug \
  -H 'Content-Type: application/json' \
  -d '{"code":"x = 1 / 0","problem":"Identify the failure","mode":"demo"}'
```

Custom offline code receives static diagnostics but no arbitrary automatic repair. Use a built-in exercise or live mode to generate a patch.

## Development tests

```bash
.venv/bin/python -m pytest -q
```

Verified 37 tests in the development environment: static analysis, demo cases, LangGraph orchestration and retries, mocked provider responses, sandbox command restrictions, FastAPI endpoints, a follow-up graph with reviewer context, and Streamlit direct-code/editor/follow-up interactions. See .github/workflows/test.yml for automated GitHub Actions.

## Scope and limitations

- Python only; no arbitrary repository-wide repair, code editor integration, autonomous commits or general chat agent.
- Offline mode performs limited static analysis and deterministic repairs for its three exact examples. It is not generative AI.
- Live Groq calls and real Docker execution require your credentials and local Docker. They were not exercised against those live services during package verification.
- The Streamlit widget flow was tested; a full browser visual inspection was unavailable in the build environment.
- SQLite stores case source, follow-up context and reports unencrypted in data/devpilot.db. Delete individual sessions in the interface or remove the database when the app is stopped. Do not commit it.
- Local API has no authentication and binds to loopback in run.sh. Add authentication, authorization, rate limiting, privacy controls and hardened workload isolation before hosting publicly.
- This is an educational portfolio prototype, not a production-grade security scanner.

## Publish your project

Review the repository before making it public. The included .gitignore excludes credentials, virtual environments and local history. Create an empty GitHub repository and use:

```bash
git init
git add .
git commit -m "Build DevPilot AI debugging workbench"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/DevPilot-AI.git
git push -u origin main
```


## Upgrade from v1.0

Extract this ZIP into a separate directory rather than overwriting your working copy. Copy your existing .env privately from the old folder to the new project (never share real keys). If you want to keep old saved history, stop both versions and copy the old data/ directory to the new one. Existing v1.0 reports are compatible: follow-up links are stored in report JSON; no database migration is required. Then run bash run.sh in the new folder.
