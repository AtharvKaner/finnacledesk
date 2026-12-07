# Requirements Verification Questions: Module 4

## Q1: Date age calculation — which day counts as day zero?
If today is December 9 and the expense date is December 9 (same day), is that zero days old or one day old?

**Options:**
A. Zero days old (same-day claims pass the 30-day rule)  
B. One day old (same-day claims are already one day into the window)  
C. Other (please describe)

**Recommended:** A — Intuitively, an expense from today is zero days old, and "30 days" means up to and including 30.

[Answer]:A

---

## Q2: Duplicate check — does the duplicate refusal happen before or after the age check?
The tests show that if a claim is both a duplicate and over 30 days old, FIN-008 (duplicate) wins. Should duplicate always be checked last (after FIN-001 and FIN-003), or should it be checked in a different order?

**Options:**
A. Check in this order: FIN-001 (amount), FIN-003 (age), FIN-008 (duplicate), and refuse with whichever fails first  
B. Check FIN-008 first, then FIN-001 and FIN-003  
C. Check all three always, and refuse with FIN-008 if it fails even if others also fail  
D. Other (please describe)

**Recommended:** C — The test `test_a_duplicate_wins_over_the_deadline` expects FIN-008 to be the refusal reason even when the claim is 38 days old, which means we evaluate all three rules and give priority to duplicate refusals.

[Answer]:C

---

## Q3: What counts as "extra spaces" when comparing vendor names?
"Cafe  Aroma " (with two spaces between words and trailing space) should match "CAFE AROMA". Should we normalize by collapsing all runs of whitespace to a single space and stripping leading/trailing spaces?

**Options:**
A. Collapse any sequence of whitespace (spaces, tabs, newlines) to one space, strip, then lowercase  
B. Only collapse multiple spaces to one space, strip, then lowercase  
C. Other (please describe)

**Recommended:** A — The most robust normalization for user-entered or OCR-read vendor names.

[Answer]:A

---

## Q4: What if the expense_date string in the claim is not a valid date?
Should `decide_claim()` assume the date is always valid (since it comes from confirmed claims), or should it handle invalid dates by sending to manager review?

**Options:**
A. Assume the date is always valid YYYY-MM-DD (no error handling needed)  
B. Send to manager review if the date is invalid  
C. Other (please describe)

**Recommended:** A — The claim has already been confirmed by the employee, and the tests use valid dates. Error handling would add complexity the tests don't require.

[Answer]:A

---

## Q5: If a claim's amount exactly equals the meal limit, does it pass FIN-001?
For example, a grade 3 employee submits ₹2,500 (the exact limit). The test `test_exactly_at_the_meal_limit_passes` expects approval.

**Options:**
A. Amount ≤ limit passes (at or under)  
B. Amount < limit passes (strictly under)  
C. Other (please describe)

**Recommended:** A — The test and docstring say "at or under the limit".

[Answer]:A

---

## Assumptions

I am assuming:

1. **No validation needed beyond the three rules:** If a claim has an empty vendor string or zero amount, the function will still run the three checks. Those edge cases are not in the test file.

2. **Earlier claims list can be empty:** A new employee with no history will have `earlier_claims = []`, and the duplicate check will pass.

3. **The `rules` dict will always have the expected shape:** `{"meal_limit": {"1": 1500.0, ...}, "max_age_days": 30}`. The tests use this exact structure.

4. **Grades are text strings:** "1", "2", "3", or "" (empty string if unknown). Not integers.

5. **All three checks run every time:** Even if FIN-001 or FIN-003 fails, we still record all three check results in the returned `checks` list, because the tests expect all three.

If any of these assumptions are wrong, please let me know.
