# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules: FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate detection. The function will:
- Extract the meal limit for the employee's grade from `rules["meal_limit"]`.
- Calculate the age of the expense in days: `(today - expense_date).days`.
- Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` for fast duplicate lookup.
- Evaluate all three rules, recording each check result.
- Return the decision based on which rules passed: refuse for duplicate or age, manager review for amount issues, approve only if all three pass.

## Tests to Write

No new test files. The locked test file `tests/test_module4.py` already has 11 tests covering all requirements. I will run:
- `uv run pytest tests/test_module4.py` — the module's tests
- `uv run pytest` — the full suite including earlier modules
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test through the chat API
- `uv run check.py` — linter and type checks

## What This Plan Will NOT Do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are given and work. They stay as they are.
- **Not adding AUTO-001 logic:** The desk's automatic-approval guardrails (category check, order phrase detection, ₹2,000 limit) are already in `claim_decision.py`. The student's `decide_claim()` only implements the three financial rules.
- **Not touching the database or CSV files:** `decide_claim()` is pure. It receives `earlier_claims` as an argument, already fetched by `claim_decision.py`.
- **Not creating extra test files:** The locked tests are complete. If needed later, an extra test file can be added, but it's not part of this plan.

## Scope

This is one unit of work: fill in one function in one file. The implementation is about 40–50 lines of plain Python with no dependencies beyond `datetime`.
