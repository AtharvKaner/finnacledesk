# Module 3a: Audit trail

## Start, 2026-12-06T10:55:06Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code: MCP server pattern in server.py, test expectations in test_module3a.py, data files, mcp_runtime.py passing context.
**Decision:** Starting Module 3a. Creating guide-docs structure and moving to Requirements stage.

## Requirements, 2026-12-06T11:06:12Z
**Student said:** "done i have written the answers"
**Done:** Requirements document written with goal, six functional requirements, three guardrails, and eight test mappings.
**Decision:** Waiting for approval to proceed to Execution plan.

## Requirements approved, 2026-12-06T11:08:16Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-06T11:08:42Z
**Student said:** (continuing after approval)
**Done:** Execution plan written: change only server.py, add helper function and tool, run four test commands.
**Decision:** Waiting for approval to proceed to Code generation plan.

## Execution plan approved, 2026-12-06T11:12:06Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to Code generation plan stage.

## Code generation plan, 2026-12-06T11:12:48Z
**Student said:** (continuing after approval)
**Done:** Code generation plan written with 5 sections: imports, Pydantic model, helper function, tool function, test runs. Each has checkboxes.
**Decision:** Waiting for approval to proceed to Code and test run.

## Code generation plan approved, 2026-12-06T11:14:59Z
**Student said:** "approved"
**Done:** Code generation plan approved.
**Decision:** Starting to write code.

## Code and test run, 2026-12-06T11:17:25Z
**Student said:** (continuing after approval)
**Done:** All code written and all tests passed. Added imports, Pydantic model, helper function, and tool function to server.py.
**Decision:** Waiting for student to run done checks and approve for Finish stage.

## Finish, 2026-12-06T11:24:12Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-state.md and audit.md. Ready to stage files and commit.
**Decision:** Staging files, checking for keys, then committing.
