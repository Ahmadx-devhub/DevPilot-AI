# Beginner's learning guide

DevPilot is intentionally modular. Read one file at a time. This guide refers to the shipped implementation rather than an imaginary architecture.

## 1. Start with no model

Run `bash run.sh` and use the division-by-zero sample. The sample expects None for empty input, which removes an ambiguous design decision. The offline workflow is a deterministic teaching example.

## 2. Understand the Python tools

Read tools/syntax_checker.py first: ast.parse turns a string of Python into a tree or raises a syntax error. It does not run the source.

Read tools/code_analyzer.py next: the analyzer walks the AST and recognizes mutable default arguments, literal-zero divisors, possible division by len(...) and bare except handlers. It is deliberately not a complete linter.

Read tools/code_diff.py: difflib.unified_diff produces a line-by-line comparison. This is how the UI can review changes without modifying your code.

## 3. Learn structured outputs

Read core/schemas.py. Each agent returns one small Pydantic model: Plan, Analysis, Fix, TestPlan, Review. Pydantic validates the shape so the frontend does not need to parse arbitrary prose.

Example: an issue has title, explanation, severity and optional line number.

## 4. Learn the LLM chain

Read core/llm.py. The call_agent function creates a prompt template and PydanticOutputParser. LCEL connects the prompt, an HTTP call to Groq through RunnableLambda, and the parser. Input strings are passed as variables, not interpolated into the system prompt.

Each individual prompt is in prompts/. A Groq key is loaded privately from .env.

## 5. Read the agents

- planner.py turns requirements into a plan.
- analyzer.py combines the code with static checks.
- fixer.py proposes an entire corrected source file; no source file is changed.
- tester.py generates tests from original code and intended behavior, checks for assertions, and optionally invokes tools/test_runner.py.
- reviewer.py uses the verification outcome—not the LLM's confidence—to determine the displayed verdict.

The offline path is deliberately simple and limited to three known exercises. The live path calls the LLM for custom code.

## 6. Learn LangGraph

graph/state.py: DebugState is a TypedDict that describes what information can travel between nodes.

graph/nodes.py: imports the functions defined in agents. The graph has no hidden tool registry.

graph/edges.py: determines whether verification failure warrants one more fix attempt.

graph/workflow.py: StateGraph adds nodes and edges in order, then compiles. The stream method yields incremental node updates. The generator emits progress events and a complete report. There is no indefinite self-repair loop.

Trace the sample: planner -> analyzer -> fixer -> tester -> reviewer. In live mode on failures, reviewer -> fixer -> tester -> reviewer, then stop after at most two attempts.

## 7. Understand execution safety

Read tools/test_runner.py: syntax checks run first. If the user did not enable execution, return Skipped. If there is no test or Docker is unavailable, report that honestly.

Read tools/sandbox.py last. It creates a tiny temporary directory, passes a list of arguments to Docker (never a shell string), and caps runtime, output, memory and processes. Do not replace it with eval, exec or an unrestricted subprocess call on the host.

## 8. API and memory

backend/main.py creates FastAPI. backend/routes.py validates input, streams graph progress, persists the result, and serves history records. core/memory.py uses parameterized SQLite statements. It stores debugging reports, not LLM conversation memory.

## 9. Frontend

frontend/app.py owns session state and visible controls. frontend/api_client.py calls FastAPI. frontend/styles.py contains only presentation CSS. Read frontend/app.py after the backend so the API calls make sense.

## 10. Exercises to try

1. Add a static analyzer rule for a small Python code smell and write a pytest.
2. Add another offline exercise in core/examples.py.
3. Change the Planner prompt and observe a live response with a Groq key.
4. Inspect the trace for a mocked retry in tests/test_graph.py.
5. Add an endpoint to filter saved reports by verdict.

Do not increase permissions or remove resource limits to make a failing test pass.


## 11. New in v1.1: follow-up repairs

frontend/report.py displays the diagnosis then proposed code directly. Explain fix reads already-generated agent reasoning and changes without another API request. The native Streamlit code block has a copy control, Download Python exports unchanged proposal bytes, and Load into editor puts the proposal into session state only.

Read core/followup.py: prepare_followup converts an existing saved proposal to a new DebugRequest and uses a small followup_context dictionary to retain reviewer notes and explicit refinement instructions. The original requirement stays unchanged, while the previous proposed code becomes the baseline. In backend/routes.py, followup_stream passes this new request through the same graph. In graph/workflow.py, parent_id is added to the child report; the prior report is not changed. Nodes read additional context using state.get("followup_context", {}). The SQLite schema remains unchanged because report details are stored as JSON.
