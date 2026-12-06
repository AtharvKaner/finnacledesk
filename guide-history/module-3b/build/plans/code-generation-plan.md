# Code Generation Plan — Module 3b

## `guard.py`: `refusal_for(text, asker_id)`

- [x] Import `re` at the top of the file
- [x] Define the regex pattern `STAFF_ID = re.compile(r"[Ee]\d{3,4}")`
- [x] Find all staff IDs in the text using `STAFF_ID.findall(text)`
- [x] Normalize each found ID to uppercase for comparison
- [x] Check if any normalized ID is different from the asker's ID (also normalized)
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own information."}`
- [x] Otherwise return `None`

## `agent.py`: `answer(session, text, asker_id)`

- [x] Import necessary types: `from typing import TypedDict, Annotated` and `from operator import add`
- [x] Import LangGraph: `from langgraph.graph import StateGraph, END`
- [x] Import Gemini types: `from google.genai import types`
- [x] Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define the `State` TypedDict with 8 fields: `contents`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps`, `tool_results`, `last_tool_calls` (use `Annotated[list, add]` for the lists that accumulate)
- [x] Define `model_step(state: State) -> State` function:
  - [x] Call `call_model(state["contents"], tools)` where `tools` is passed from the outer scope
  - [x] Increment `state["ai_calls"]` by 1
  - [x] Add the usage counts to the running totals
  - [x] Append the model's Content to `state["contents"]`
  - [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] Store the text reply in a `reply` field (for final extraction)
  - [x] Store `result["tool_calls"]` in `state["last_tool_calls"]` for the edge to check
  - [x] Return the updated state dict
- [x] Define `tool_step(state: State) -> State` function:
  - [x] For each call in `state["last_tool_calls"]`, call `call_tool(session, call.name, call.args, asker_id)` in a try/except to catch errors
  - [x] Collect `(call, result_or_error)` tuples
  - [x] For each result, append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] For each successful result, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `tool_reply(calls_and_results)` to `state["contents"]`
  - [x] Clear `state["last_tool_calls"]` (set it to empty list)
  - [x] Return the updated state dict
- [x] Define `should_continue(state: State) -> str` function:
  - [x] If `state["last_tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tool_step"`
  - [x] Otherwise return `END`
- [x] In the main `answer()` function body:
  - [x] Call `list_tools(session)` once and store in `tools` variable
  - [x] Create the StateGraph with `State`
  - [x] Add the two nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
  - [x] Set the entry point to `"model_step"`
  - [x] Add conditional edge after model_step: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
  - [x] Add edge after tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
  - [x] Compile the graph
  - [x] Define initial state with the user's message and all counters at zero
  - [x] Invoke the graph and get the final state
  - [x] Extract and return the dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results`

## Verification steps (after code is written)

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and confirm it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and confirm it's refused with no AI call or tool call
- [x] Run `uv run check.py` and confirm every line passes
