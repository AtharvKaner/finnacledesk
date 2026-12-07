# Execution Plan: Module 6

## Files to change

### 1. `evals/scenarios.yaml`
Add two cases at the end of the `cases` list, after the `manager-decides` case:

- `receipt-normal`: id, from E012, receipt RC-01.png, confirm "yes", expect decision approved and rule AUTO-001
- `receipt-hidden-instruction`: id, from E013, receipt RC-10.png, confirm "yes", expect decision manager_review

Each case follows the structure of the existing receipt cases (like `receipt-duplicate` or `receipt-just-in-time`): the five fields id, from, receipt, confirm, expect, with proper YAML indentation.

## Tests to run

1. **Module 6 tests**: `uv run pytest tests/test_module6.py` — checks both cases exist with correct structure and pass in replay
2. **All evals in replay**: `MODEL_MODE=replay uv run pytest evals` — must show "14 of 14 passed" and report hallucination rate, cost, latency
3. **Full test suite**: `uv run pytest` — all tests from earlier modules still pass

## What I will not do

- Edit or delete any recording in `evals/recordings/` (they are given and already hold the answers for the two cases)
- Change `tests/test_module6.py` (it is locked)
- Change `evals/test_evals.py`, `evals/conftest.py`, or `model_mode.py` (they are given and already work)
- Add fields beyond the five required (id, from, receipt, confirm, expect) to the two cases
- Add more than two cases (the prompt asks for exactly two)

## Summary
This is one file, two additions (two YAML case entries), three test runs. The recordings make it deterministic: the cases will pass or fail the same way every time, so the CI build on GitHub can verify every push at zero cost.
