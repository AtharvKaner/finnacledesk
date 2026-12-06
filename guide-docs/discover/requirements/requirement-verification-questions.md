# Module 3a: Requirement Verification Questions

## Question 1: Error behavior when no asker is present
When the tool is called without an `asker_id` in the request's `_meta`, what should the tool do?

- **A. Return an empty list** (the model might interpret this as "the employee has no claims")
- B. Raise a ValueError with a message like "No asker_id found in request context"
- C. Raise a RuntimeError with a message like "No asker_id found in request context"
- D. Other (please describe)

**Recommended:** B  
**Why:** The test expects an error with "asker" in the message. ValueError is the standard Python exception for missing or invalid values.

[Answer]: B

---

## Question 2: Sorting order
The requirement says claims should come "newest first". Should this be sorted by:

- **A. `expense_date`** (the date the expense occurred)
- B. `submitted_on` (the date the claim was submitted)
- C. Other (please describe)

**Recommended:** B  
**Why:** For a Finance desk, claims are usually tracked by submission date. The test expects E012's claims as ["EXP-0031", "EXP-0027"], and those have submitted_on dates of 2026-12-02 and 2026-11-21, which is newest first by submission date.

[Answer]:A

---

## Question 3: Handling unknown employees
When the tool is called by an employee_id that exists in `_meta` but has no claims in `expense_claims.csv` (like E999), should it:

- **A. Return an empty list []**
- B. Raise an error saying the employee was not found
- C. Other (please describe)

**Recommended:** A  
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This makes sense: an employee exists but just hasn't submitted claims yet.

[Answer]:A

---

## Question 4: Amount field format
The `amount` field in `expense_claims.csv` contains numeric values like 650, 900, 4200. Should these be returned as:

- **A. Numbers** (650)
- B. Strings** ("650")
- C. Formatted strings with currency symbol ("₹650")
- D. Other (please describe)

**Recommended:** A  
**Why:** JSON naturally supports numbers. The description should state these are in rupees, but the value itself should be a number for the model to work with mathematically if needed.

[Answer]: A

---

## Question 5: CSV reading approach
The tool needs to read `data/expense_claims.csv` on each call. Should we:

- **A. Use Python's built-in `csv` module** to read the file each time
- B. Load and cache the claims data once when the server starts
- C. Use pandas to read the CSV
- D. Other (please describe)

**Recommended:** A  
**Why:** Module 3a is about one simple tool. The built-in csv module is sufficient, adds no dependencies, and the data file is small. Caching can come later if performance matters.

[Answer]: A

---

## Assumptions

1. **The CSV file path:** I'll assume `data/expense_claims.csv` is relative to the project root, since the MCP server's cwd is set to PROJECT_FOLDER in `mcp_runtime.py`.

2. **All CSV fields are returned:** The tool will return every field from the CSV row: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

3. **The Pydantic input model:** To enforce "no inputs," I'll create an empty Pydantic model like `class GetMyExpenseClaimsInput(BaseModel): pass`, and use it in the tool's signature.

4. **Logging:** Following the existing pattern in `search_handbook`, I'll log at INFO level to stderr when the tool is called, showing which employee asked.

5. **Field name consistency:** I'll keep the CSV's field names exactly as they appear (decided_by, submitted_on) rather than converting to camelCase, since the test checks for these exact field names.
