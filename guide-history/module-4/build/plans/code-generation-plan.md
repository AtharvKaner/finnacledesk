# Code Generation Plan: Module 4

## Steps

### Step 1: Import datetime.date if not already present
- [x] Check the imports at the top of `claim_rules.py`. `date` is already imported for the type hint, so no change needed here.

### Step 2: Write the vendor normalization helper
- [x] Inside `decide_claim()`, write a helper function `normalize_vendor(vendor: str) -> str` that:
  - Splits the vendor string on whitespace (which collapses all whitespace to word boundaries)
  - Joins the words with a single space
  - Converts to lowercase
  - Example: `"Cafe  Aroma "` becomes `"cafe aroma"`

### Step 3: Build the duplicate lookup set
- [x] Create a set `seen` by iterating over `earlier_claims` and adding `(normalize_vendor(claim["vendor"]), claim["expense_date"])` for each claim.
- [x] This is built once before the checks, so each duplicate check is O(1).

### Step 4: Implement FIN-001 (meal limit check)
- [x] Get the meal limit for the claim's grade: `limit = rules["meal_limit"].get(claim["grade"])`.
- [x] If `limit` is `None` (grade not in the dict), the check fails: `passed = False`.
- [x] Otherwise, `passed = claim["amount"] <= limit`.
- [x] Record the check: `{"rule_id": "FIN-001", "name": "Meal expense within grade limit", "checked": "...", "passed": passed}`.
- [x] The `"checked"` string describes what was compared, e.g., "₹1,200 against limit ₹2,500 for grade 3" or "grade '' has no known limit".

### Step 5: Implement FIN-003 (deadline check)
- [x] Parse the expense date: `expense_date = date.fromisoformat(claim["expense_date"])`.
- [x] Calculate age in days: `age_days = (today - expense_date).days`.
- [x] Check if within the deadline: `passed = age_days <= rules["max_age_days"]`.
- [x] Record the check: `{"rule_id": "FIN-003", "name": "Submitted within deadline", "checked": "...", "passed": passed}`.
- [x] The `"checked"` string shows the age and the limit, e.g., "2 days old, deadline is 30 days".

### Step 6: Implement FIN-008 (duplicate check)
- [x] Normalize the claim's vendor: `norm_vendor = normalize_vendor(claim["vendor"])`.
- [x] Check if `(norm_vendor, claim["expense_date"])` is in the `seen` set.
- [x] `passed = (norm_vendor, claim["expense_date"]) not in seen`.
- [x] Record the check: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "...", "passed": passed}`.
- [x] The `"checked"` string shows what was looked up, e.g., "('cafe aroma', '2026-12-07') against 0 earlier claims" or "duplicate of an earlier claim".

### Step 7: Determine the decision and decided_by
- [x] Collect the three checks in order: `checks = [fin001_check, fin003_check, fin008_check]`.
- [x] Apply the decision logic:
  - If FIN-008 failed: `decision = "refused"`, `decided_by = "FIN-008"`.
  - Else if FIN-003 failed: `decision = "refused"`, `decided_by = "FIN-003"`.
  - Else if FIN-001 failed: `decision = "manager_review"`, `decided_by = ""`.
  - Else all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`.
- [x] This priority ensures duplicate wins over age, and anything not clearly fine goes to manager review.

### Step 8: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

### Step 9: Run the module's tests
- [x] Run `uv run pytest tests/test_module4.py -v` and confirm all 11 tests pass.

### Step 10: Run the full test suite
- [x] Run `uv run pytest` and confirm all tests pass, including the earlier modules.

### Step 11: Run the integration test
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to file the receipt.
- [x] Run `uv run ask.py "Yes, file it" --as E012` to confirm the claim.
- [x] Verify the output shows "Approved automatically (AUTO-001)".

### Step 12: Run the linter
- [x] Run `uv run check.py` and confirm every check passes.
