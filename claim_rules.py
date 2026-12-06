"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    def normalize_vendor(vendor: str) -> str:
        """Normalize a vendor name: collapse whitespace, strip, lowercase."""
        return " ".join(vendor.split()).lower()

    # Build the duplicate lookup set once
    seen = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}

    # FIN-001: Meal limit check
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known limit"
    else:
        fin001_passed = claim["amount"] <= limit
        fin001_checked = f"₹{claim['amount']:,.2f} against limit ₹{limit:,.2f} for grade {grade}"

    # FIN-003: Deadline check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old, deadline is {max_age} days"

    # FIN-008: Duplicate check
    norm_vendor = normalize_vendor(claim["vendor"])
    claim_key = (norm_vendor, claim["expense_date"])
    fin008_passed = claim_key not in seen
    if fin008_passed:
        fin008_checked = f"({norm_vendor!r}, {claim['expense_date']!r}) against {len(earlier_claims)} earlier claim(s)"
    else:
        fin008_checked = f"duplicate of an earlier claim: ({norm_vendor!r}, {claim['expense_date']!r})"

    # Collect checks
    checks = [
        {"rule_id": "FIN-001", "name": "Meal expense within grade limit", "checked": fin001_checked, "passed": fin001_passed},
        {"rule_id": "FIN-003", "name": "Submitted within deadline", "checked": fin003_checked, "passed": fin003_passed},
        {"rule_id": "FIN-008", "name": "Not a duplicate", "checked": fin008_checked, "passed": fin008_passed},
    ]

    # Determine decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
