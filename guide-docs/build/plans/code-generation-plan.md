# Module 3a: Code Generation Plan

## Steps

### 1. Add imports to `finnacle_mcp_server/server.py`
- [x] Add `import csv` at the top (for reading the CSV file)
- [x] Add `from pathlib import Path` (for constructing the path to data/expense_claims.csv)

### 2. Create the empty Pydantic input model
- [x] Define `class GetMyExpenseClaimsInput(BaseModel): pass` after the existing `SearchHandbookInput` class
- [x] This model has no fields, enforcing that the tool accepts no arguments from the AI model

### 3. Write the helper function `_read_expense_claims`
- [x] Define `def _read_expense_claims(asker_id: str) -> list[dict]:` after the Pydantic models
- [x] Construct the path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the CSV with `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Convert `amount` from string to int for each filtered row
- [x] Sort the filtered claims by `expense_date` in descending order (newest first)
- [x] Return the sorted list of claim dictionaries

### 4. Write the tool function `get_my_expense_claims`
- [x] Add the `@mcp.tool()` decorator
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write a docstring for the AI model describing:
  - What the tool returns (the asker's expense claims as JSON)
  - Each field and its format (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as a number, status, decided_by, submitted_on as YYYY-MM-DD)
  - That it takes no input
- [x] Read the asker: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id` is None, raise `ValueError("No asker_id found in request context")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call the helper: `claims = _read_expense_claims(asker_id)`
- [x] Return JSON: `return json.dumps(claims, ensure_ascii=False)`

### 5. Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify every line passes
