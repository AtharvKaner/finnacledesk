# Module 3a: Execution Plan

## Files to Change

**1. `finnacle_mcp_server/server.py`**  
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- A helper function `_read_expense_claims(asker_id: str) -> list[dict]` that reads `data/expense_claims.csv`, filters by employee_id, sorts by expense_date descending, and returns the claims as a list of dictionaries
- The `@mcp.tool()` decorated function `get_my_expense_claims(ctx: Context) -> str` that:
  - Reads the asker from `ctx.request_context.meta` using `getattr()`
  - Raises ValueError if no asker is present
  - Calls the helper function
  - Returns JSON (using `json.dumps()`)
  - Logs the call to stderr

## Tests to Run

**1. `uv run pytest tests/test_module3a.py`**  
Runs all six locked tests to verify the tool's behavior.

**2. `uv run tools_check.py --as E017`**  
Verifies E017 sees only their claim EXP-0033.

**3. `uv run tools_check.py --as E012`**  
Verifies E012 sees only their claims EXP-0031 and EXP-0027 in correct order.

**4. `uv run check.py`**  
Verifies no hardcoded keys and code quality.

## What We Will Not Do

- **No changes to `mcp_runtime.py`, `handler.py`, or `main.py`:** The existing infrastructure already passes `asker_id` correctly through `_meta`.

- **No changes to `tests/test_module3a.py`:** The test file is locked and already covers all requirements.

- **No changes to data files:** `expense_claims.csv` and `employees.csv` are given test data.

- **No caching:** The tool reads the CSV on each call. Performance optimization is not in scope for this module.

- **No validation of employee existence:** If an employee ID is in `_meta` but not in `employees.csv`, we still process the request (returning an empty list if they have no claims).

- **No agent integration yet:** Module 3b will build the agent that decides when to call this tool. For now, the tool is tested through `tools_check.py` and the pytest suite.
