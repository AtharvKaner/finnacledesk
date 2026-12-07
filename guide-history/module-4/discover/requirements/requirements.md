# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that decides whether a confirmed expense claim is approved, refused, or sent to a manager, using three financial rules. The function accepts all its data as arguments (no AI calls, no file reads, no database queries), which makes it fast to test and impossible to fool with manipulated receipt text.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively. If the grade is not recognized (empty string or not in the rules), the claim goes to manager review, never to automatic approval.

**Tested by:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: FIN-003 Deadline (30 Days)
The expense date must be at most 30 calendar days old. An expense from today (day 0) or 30 days ago passes. An expense 31 days old is refused. Date age is calculated as `(today - expense_date).days`, and dates are compared as `datetime.date` objects, never as strings.

**Tested by:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: FIN-008 Duplicate Detection
A claim is a duplicate if the employee has already filed a claim with the same vendor and expense date. Vendor names are normalized: all whitespace (spaces, tabs, newlines) collapses to a single space, leading and trailing spaces are stripped, and comparison is case-insensitive. For efficiency, build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims`, so each duplicate check is a single lookup.

**Tested by:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decision Logic
Evaluate all three rules in order: FIN-001, FIN-003, FIN-008. Record each check result (rule ID, name, what was compared, passed True/False). The decision is:
- **Refused** with `decided_by` "FIN-008" if the duplicate check fails, even if other rules also fail.
- **Refused** with `decided_by` "FIN-003" if the age check fails and duplicate passes.
- **Manager review** with `decided_by` "" (empty string) if the amount check fails (over limit or no limit known for the grade).
- **Approved** with `decided_by` "AUTO-001" only if all three rules pass.

Anything not clearly fine goes to manager review, never to approval.

**Tested by:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR5: Return Structure
Return a dict with keys `decision` (str), `decided_by` (str), and `checks` (list of dicts). Each check dict has `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (bool).

**Tested by:** `test_each_check_says_what_was_compared`.

## Guardrails

**G1: No side effects.** `decide_claim()` reads only its arguments and returns a result. It does not call an AI model, read files, query a database, or check the system clock. This makes it deterministic, testable with no setup, and immune to prompt injection attacks hidden in receipt text.

**Code enforces it:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. All logic is pure calculation.

**G2: Conservative refusals.** A missing or unrecognized grade sends the claim to manager review, not approval. A claim one rupee over the limit goes to review. Only claims that pass all three rules clearly are approved automatically.

**Code enforces it:** Each rule check has an explicit `if passed` condition. The final decision logic requires all checks to pass for approval.

**G3: Duplicate priority.** When a claim violates multiple rules, the duplicate refusal (FIN-008) takes precedence over the age refusal (FIN-003). This prevents an employee from resubmitting an old duplicate and having it rejected only for age, which would hide the duplicate attempt.

**Code enforces it:** After evaluating all three rules, the decision logic checks FIN-008 first when choosing which refusal reason to return.

## How Each Requirement Will Be Tested

- **Unit tests:** `tests/test_module4.py` has 11 tests covering each rule, edge cases (exact limit, 30 vs 31 days, vendor normalization), and decision priority. All must pass.
- **Integration test:** File RC-14 as employee E012 through the chat API. The result must be "Approved automatically (AUTO-001)" because the claim (₹1,800, grade 2, 1 day old, no duplicate) passes all three rules and the desk's AUTO-001 guardrails.
- **Full test suite:** `uv run pytest` must pass, confirming the new code does not break earlier modules.
- **Linter:** `uv run check.py` must pass, ensuring code style and type safety.
