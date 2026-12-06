# Module 3a: Requirements

## Goal
Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, sorted by expense date (newest first), as JSON. The tool enforces data privacy: an employee can never see another employee's claims.

## Functional Requirements

**FR1: Return only the asker's claims**  
The tool reads the employee ID from `ctx.request_context.meta.asker_id` (set by the desk, never by the AI model) and returns only the claims where `employee_id` matches. Claims from `data/expense_claims.csv` are filtered to this employee.

**FR2: Sort by expense date, newest first**  
Claims are sorted by the `expense_date` field in descending order, so the most recent expense appears first.

**FR3: Return all claim fields as JSON**  
Each claim includes: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number), `status`, `decided_by`, `submitted_on`. The format is a JSON array of objects.

**FR4: Accept zero inputs**  
The tool has no parameters. A Pydantic model with no fields enforces this constraint, preventing the AI model from specifying an employee ID in the tool's arguments.

**FR5: Error when no asker is present**  
If `asker_id` is missing from the request context, the tool raises a `ValueError` with a message containing "asker".

**FR6: Handle unknown employees gracefully**  
If the asker's employee ID is not in `expense_claims.csv`, return an empty list (the employee exists but has no claims).

## Guardrails

**G1: Identity comes from the system, never the model**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`. The model writes the tool's arguments, but those arguments are empty. This prevents prompt injection attacks where a user asks the model to retrieve another employee's claims.

**G2: No data leakage through logging**  
The tool logs only to stderr (using Python's `logging` module). It logs which employee called the tool, but not the claims themselves. This prevents claim data from breaking the MCP protocol, which uses stdout for communication.

**G3: CSV parsing is safe**  
The tool uses Python's built-in `csv.DictReader`, which safely handles the data file without code execution risks.

## Testing

**T1: FR1 tested by `test_an_employee_sees_only_their_own_claims`**  
Call the tool as E017. Assert the result contains only claim_id EXP-0033 (E017's claim), not claims belonging to other employees.

**T2: FR2 tested by `test_claims_come_newest_first`**  
Call the tool as E012. Assert the result is `["EXP-0031", "EXP-0027"]` in that order (expense dates 2026-12-02 before 2026-11-20).

**T3: FR3 tested by `test_each_claim_has_the_described_fields`**  
Call the tool as E017. Assert the first claim has all eight fields, and `expense_date` is in YYYY-MM-DD format.

**T4: FR4 tested by `test_the_tool_takes_no_inputs`**  
Retrieve the tool's input schema from MCP. Assert the schema has no properties.

**T5: FR5 tested by `test_a_call_with_no_asker_is_refused`**  
Call the tool without setting `asker_id` in `_meta`. Assert the result is an error and the message contains "asker".

**T6: FR6 tested by `test_an_unknown_employee_gets_no_claims`**  
Call the tool as E999 (not in the CSV). Assert the result is an empty list.

**T7: Integration tested by `tools_check.py`**  
Run `uv run tools_check.py --as E017` and verify it lists EXP-0033. Run with `--as E012` and verify it lists EXP-0031 and EXP-0027.

**T8: Code quality tested by `check.py`**  
Run `uv run check.py` to verify no keys are hardcoded and the code follows project standards.
