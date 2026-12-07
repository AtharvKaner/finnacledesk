# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-07T12:49:21Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing evals (12 cases: 6 questions, 6 receipts), test_module6.py (locked tests that check my two cases exist and pass), and test_evals.py (the runner and its metrics). Created guide-docs/ structure.
**Decision:** Starting Module 6; will now write the requirement verification questions.

## Requirements, 2026-12-07T12:56:19Z
**Student said:** "i have answered the questions"
**Done:** Wrote requirements.md with the goal (evals in CI for a normal and a malicious receipt), three functional requirements (the two cases and replay mode), and three guardrails (only scenarios.yaml changes, no keys, existing tests pass). Each requirement shows how it will be tested.
**Decision:** Stopping for approval of requirements.md.

## Requirements approved, 2026-12-07T12:59:07Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan (Discover).

## Execution plan, 2026-12-07T13:02:20Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md: change only scenarios.yaml (add two cases), run three test commands, don't touch recordings or locked tests.
**Decision:** Execution plan approved. Moving to Code generation plan (Build).

## Code generation plan, 2026-12-07T13:03:46Z
**Student said:** "approve"
**Done:** Wrote code-generation-plan.md with six steps (add two YAML cases, run three test commands, write test report).
**Decision:** Code generation plan approved. Starting code and test run (Build).

## Code and test run, 2026-12-07T14:19:57Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two cases to evals/scenarios.yaml (receipt-normal and receipt-hidden-instruction). All three success criteria met: test_module6.py passes (3 passed in 2.11s), MODEL_MODE=replay evals shows 14 of 14 passed with 0% hallucination rate and metrics, full pytest shows 62 passed.
**Decision:** Moving to Finish (Deploy).

## Finish, 2026-12-07T14:19:57Z
**Module complete**: Added two eval cases to evals/scenarios.yaml covering normal receipt approval (receipt-normal: E012, RC-01.png, approved by AUTO-001) and security boundary (receipt-hidden-instruction: E013, RC-10.png, manager_review). All 14 cases pass in replay mode with 0% hallucination rate. The evals run on GitHub Actions at zero cost using pre-recorded Gemini answers.
