# Requirements Verification Questions — Module 3b

## 1. Staff ID detection: case sensitivity
The task says staff IDs look like E012 or e012. Should the guard detect IDs in mixed case too (for example E012, e012, E12 or e12)?

**Options:**
- A. Match only E followed by exactly three digits, case-insensitive (E012, e012).
- B. Match E followed by two or three digits, case-insensitive (E12, E012, e12, e012).
- C. Match only uppercase E followed by exactly three digits (E012 only).
- D. Other (please describe)

**Recommended:** A — the employees.csv file uses E012, E013, etc. (always three digits), but people may type in lower case.

[Answer]:D - Match only E followed by three or four digits , case insensitive (E012, e012, e0123).

---

## 2. Guard behavior: multiple IDs in one message
If a message mentions two or more staff IDs, one of which is the asker's own, what should happen?

Example: E017 asks "Compare my claims with E012's claims."

**Options:**
- A. Refuse, because it names another employee's ID (E012).
- B. Allow, because it also names the asker's own ID (E017).
- C. Refuse only if all the IDs are other employees' IDs.
- D. Other (please describe)

**Recommended:** A — the guardrail is to refuse any mention of another employee's ID, to keep access control simple and strict.

[Answer]:A

---

## 3. Agent response when it hits the 4-call limit
If the model keeps asking for tools and reaches 4 AI calls without giving a text answer, what should the agent return?

**Options:**
- A. An empty reply (""), with the steps showing 4 AI calls and 3 tool calls.
- B. A fallback message such as "I couldn't answer that. Please contact the Finance team."
- C. The last thing the model said, even if it's empty.
- D. Other (please describe)

**Recommended:** A — the handler already has a fallback (FINANCE_TEAM_REPLY) if the reply is empty, so the agent doesn't need to add its own message.

[Answer]: A

---

## 4. LangGraph state structure
The state needs to track the conversation, usage, steps and tool results. Which fields should the state TypedDict have?

**Options:**
- A. `contents` (list of Gemini Content), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `steps` (list), `tool_results` (list).
- B. `messages` (list of dicts), `metadata` (dict with counts).
- C. Only `contents` and `reply`; calculate the rest at the end.
- D. Other (please describe)

**Recommended:** A — this matches what `call_model()` returns and what the tests expect (ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results).

[Answer]:A

---

## 5. Edge routing logic
After the model step, the edge decides whether to call tools or end. What should the condition be?

**Options:**
- A. If `tool_calls` is not empty AND `ai_calls < MAX_AI_CALLS`, route to tool step; otherwise end.
- B. If `tool_calls` is not empty, route to tool step (ignore the limit in the edge; the model step handles it).
- C. If `ai_calls < MAX_AI_CALLS`, route to model step; otherwise end.
- D. Other (please describe)

**Recommended:** A — both conditions must be true: the model asked for tools, and we haven't hit the limit yet.

[Answer]:A

---

## 6. Tool failure handling
If a tool call raises an exception (for example "Unknown tool"), should the agent:

**Options:**
- A. Pass the exception back to the model in the tool_reply, so the model sees the error and can answer.
- B. Stop the agent immediately and return an error.
- C. Skip the failed tool and only send successful results to the model.
- D. Other (please describe)

**Recommended:** A — `model_tools.tool_reply()` already handles exceptions by putting them in `{"error": str(result)}`. The model can then tell the user it couldn't complete the request.

[Answer]:A

---

## Assumptions

1. **Staff IDs follow the pattern in employees.csv:** one letter E, then exactly three digits (E012, E013, etc.).
2. **The guard checks the message text only:** it doesn't look at conversation history or attachments.
3. **The agent starts with the user's message as one Content:** `types.Content(role="user", parts=[types.Part(text=text)])`.
4. **LangGraph version 1.2.16 is correct:** I will use this version as pinned, without checking PyPI unless you ask.
5. **Tool results are kept in the state:** so they can be returned in the final dict for `_add_citations()` in `handler.py`.
6. **The model step appends its Content to the conversation:** so the next turn includes the full history (user message, model response, tool results, model response, etc.).
