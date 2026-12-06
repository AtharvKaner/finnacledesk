# Execution Plan — Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `[Ee]\d{3,4}` to find staff IDs in the text (letter E, case-insensitive, followed by 3 or 4 digits).
- If any ID other than the asker's own is found, return `{"title": "...", "reason": "..."}` with a plain-English explanation.
- Otherwise return `None`.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a `State` TypedDict with: `contents` (list of Gemini Content objects), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `steps` (list), `tool_results` (list), and `last_tool_calls` (list, to pass from model step to tool step).
- Create a LangGraph `StateGraph` with two nodes:
  - `model_step`: calls `list_tools(session)` once (outside the graph, before invoking), then calls `call_model(state["contents"], tools)`, updates the state with the reply and usage, appends the AI step, and stores `tool_calls` for the edge to check.
  - `tool_step`: for each tool call in `state["last_tool_calls"]`, calls `call_tool(session, name, arguments, asker_id)`, collects results and errors, appends tool steps, appends tool results to `state["tool_results"]`, and appends `tool_reply(calls_and_results)` to `state["contents"]`.
- Add a conditional edge after `model_step`: if `last_tool_calls` is not empty AND `ai_calls < MAX_AI_CALLS`, route to `tool_step`; otherwise END.
- After `tool_step`, route back to `model_step`.
- Set `model_step` as the entry point.
- Invoke the graph with initial state: `{"contents": [types.Content(role="user", parts=[types.Part(text=text)])], "ai_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "steps": [], "tool_results": [], "last_tool_calls": []}`.
- Return a dict with `reply` (the last text from the model, or "" if none), `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.

## Tests to run

1. `uv run pytest tests/test_module3b.py` — all tests pass.
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show refusal only (no AI, no tool).
5. `uv run check.py` — all PASS.

## What I will not do

- Change the given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`).
- Add conversation memory, questions back to the user, or an allow-list (those are in the full build, not this module).
- Create extra abstractions or helper functions beyond what the two functions need.
