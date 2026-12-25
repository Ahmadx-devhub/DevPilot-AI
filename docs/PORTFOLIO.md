# DevPilot AI — portfolio notes

## Project description

DevPilot AI is a Python debugging workbench that orchestrates five specialized LangGraph agents to analyze defects, propose focused repairs, generate tests and review verification results. Its FastAPI backend streams agent progress to a Streamlit dashboard, while SQLite retains local debugging sessions.

## CV bullet suggestions

- Built a five-node LangGraph debugging workflow with Pydantic structured responses, conditional retries and human-reviewed repair proposals.
- Integrated Groq through a reusable LangChain inference pipeline and Python AST-based static analysis; implemented code diffs and optional constrained Docker test execution.
- Developed FastAPI streaming endpoints, a Streamlit investigation dashboard and SQLite report history; added 37 automated tests and GitHub Actions CI.

Only claim real cloud or container execution after verifying them on your own system.

## Suggested demo sequence

1. Start with the division-by-zero sample in offline mode.
2. Show the Planner through Reviewer trace and direct corrected-code panel.
3. Compare the original source with the proposed patch.
4. Show generated assertion cases, with skipped status if Docker is disabled.
5. Enable Docker only on a suitable local machine and repeat the sample.
6. If you have a Groq key, switch to live mode, approve the data transfer and submit a small nonconfidential custom Python bug.
7. In Live Groq, request a follow-up fix based on reviewer feedback. Show the new linked report, saved history and export.

## Interview points

Explain how typed state connects LangGraph nodes, why a conditional edge limits retries, why the generated tests remain unchanged during retries, how structured output is parsed, why static checking is not execution, and how you distinguish test-process success from verified program correctness.

## Status

Portfolio prototype, local operation only. Offline demo, mocked provider workflow, API and Streamlit widgets tested. Real provider calls and Docker sandbox execution still require validation with your own configured environment.
