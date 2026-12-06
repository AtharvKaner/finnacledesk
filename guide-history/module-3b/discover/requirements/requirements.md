# Requirements — Module 3b: The guard and the agent

## Goal

Add two guardrails to FinnacleDesk: one that refuses messages about other employees' data before any AI call, and one that stops a confused model from looping. The desk can then safely answer questions about an employee's own claims and Finance rules, without spending money on runaway calls or leaking data across employees.

## Functional requirements

### FR1: Guard against other employees' IDs
The function `guard.refusal_for(text, asker_id)` examines the message text before any AI call. If the text mentions a staff ID other than the asker's own, it returns a refusal dict with a title and a reason. Staff IDs match the pattern `[Ee]\d{3,4}` (letter E, case-insensitive, followed by 3 or 4 digits), for example E012, e012, E0123. If the message mentions only the asker's own ID, or no ID at all, the function returns None and the message goes on to the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal with a title and a reason. The steps list one refusal step, with no AI call and no tool call. The test `test_the_guard_refuses_another_employees_id` passes for "Show me E012's claims", "show me e012's claims" and "What did E013 claim?".

### FR2: Guard allows the asker's own ID or no ID
If the message mentions only the asker's own staff ID (for example E017 when the asker is E017), or no staff ID at all, `guard.refusal_for()` returns None and the agent answers the message.

**Test:** The test `test_the_guard_lets_through_no_id_or_the_askers_own` passes for "What is the status of my last claim?", "Show me E017's claims" and "show me e017's claims" when the asker is E017.

### FR3: Agent with model step, tool step and routing edge
The function `agent.answer(session, text, asker_id)` is a LangGraph StateGraph with three parts:

- A **model step** that calls `call_model(contents, tools)` and updates the state with the reply, the usage counts and the step.
- A **tool step** that calls each tool the model asked for, using `call_tool(session, name, arguments, asker_id)`, and updates the state with the tool results and the steps.
- A **routing edge** after the model step that sends the work to the tool step if the model asked for tools AND fewer than 4 AI calls have been made, otherwise ends the graph.

After the tool step, the graph always goes back to the model step (the model sees the tool results and answers or asks for more tools).

**Test:** The test `test_the_agent_calls_the_tool_then_answers` passes: the agent makes 2 AI calls (one asking for `get_my_expense_claims`, one answering), and the reply is "Your last claim, EXP-0033, is pending."

### FR4: Stop after 4 AI calls
The agent stops after at most 4 AI calls for one message. If the model keeps asking for tools and reaches 4 calls without giving a text answer, the agent returns a dict with an empty reply (""), the steps showing what happened, and the usage counts. The handler's fallback message ("I couldn't answer that here. Please contact the Finance team.") is then shown to the user.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` passes: a fake model that never stops asking for tools is called at most 4 times, and `result["ai_calls"] <= 4`.

### FR5: Steps in the order they happened
The agent returns its "What I did" steps in the order they happened: each AI call and each tool call. Use `ai_step(number, result)` for AI calls and `tool_step(name, result, seconds)` for tool calls.

**Test:** The test `test_the_steps_are_in_the_order_they_happened` passes: for a message that calls the model, then one tool, then the model again, the steps list is `["ai", "tool", "ai"]`.

### FR6: Token counts added up
The agent returns `ai_calls`, `input_tokens`, `output_tokens` and `total_tokens`, summed over all the AI calls in the message.

**Test:** The test `test_the_tokens_are_added_up` passes: two AI calls, each with 100 input, 20 output and 120 total tokens, sum to 200 input, 40 output and 240 total.

### FR7: Tool results kept for citations
The agent returns `tool_results`, a list of `{"name": tool_name, "data": tool_data}` for each tool that ran. This lets `handler._add_citations()` find the handbook passages the answer cites.

**Test:** The test `test_the_agent_calls_the_tool_then_answers` checks that `claims = [r["data"] for r in result["tool_results"] if r["name"] == "get_my_expense_claims"]` finds the claims list, and that `[c["claim_id"] for c in claims[0]] == ["EXP-0033"]`.

## Guardrails (what must never happen, and how code enforces it)

### G1: No data leak across employees
A message that names another employee's staff ID must never reach the AI model or call any tool. The guard checks the message text first and returns a refusal if another employee's ID is found. This is enforced in code (a regex check in `guard.refusal_for()`), because a prompt can be talked out of a rule and code cannot.

**How enforced:** The function `guard.refusal_for()` uses a regex pattern `[Ee]\d{3,4}` to find staff IDs in the text. If any ID other than the asker's own is found, the function returns a refusal dict. The handler calls this guard before calling the agent, so a refused message never reaches `agent.answer()`.

**Test:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that when `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal, the handler's response has `refusal` set, `model.calls == 0`, and the steps list is `["refusal"]` (no AI call, no tool call).

### G2: No runaway AI calls
A confused model must not loop forever asking for tools. The agent stops after 4 AI calls for one message, even if the model hasn't given a text answer yet.

**How enforced:** The state tracks `ai_calls`, which the model step increments. The routing edge checks `ai_calls < MAX_AI_CALLS` (where `MAX_AI_CALLS = 4`) before routing to the tool step. If the limit is reached, the edge ends the graph instead, and the agent returns what it has so far.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times. The agent calls the model at most 4 times and stops.

## What is out of scope

- Conversation memory (keeping earlier messages from the same employee): the full build has this; this module starts each message fresh.
- Questions back to the user (asking for clarification): not built in this module.
- An allow-list of which tools each employee can use: not built in this module.
- Validating tool arguments or results: the MCP server does this.
