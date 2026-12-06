# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should it include:
- **A. Only the paragraph content (strip the heading line completely)** ✓ Recommended
- B. The heading line plus paragraph content
- C. The heading in the full_content but not in the text field
- D. Other (please describe)

**Why A:** The test expects `meals["full_content"].startswith("FIN-001 Meals")` but checks that the text has "2,500" and no "FIN-003", suggesting text is just the paragraph. The full_content combines them.

[Answer]:A

---

## Question 2: Score calculation edge cases
If Chroma returns a negative distance (shouldn't happen with cosine) or distance > 2, should we:
- **A. Clamp the score strictly between 0.0 and 1.0** ✓ Recommended
- B. Return the raw (1 - distance) even if negative
- C. Raise an error
- D. Other (please describe)

**Why A:** The requirement says "score from 0 to 1" and the test checks `all(0.0 <= s <= 1.0 for s in scores)`. Clamping handles any unexpected values gracefully.

[Answer]:A

---

## Question 3: Empty search results
If the handbook index is empty or returns no results, should search() return:
- **A. An empty list []** ✓ Recommended
- B. Raise an exception
- C. Return a list with a single "no results" dict
- D. Other (please describe)

**Why A:** The handler already checks `if passages:` and handles empty lists gracefully. This follows Python conventions.

[Answer]:A

---

## Question 4: Rule ID extraction order
When multiple occurrences of the same rule ID appear in the reply, should found_rule_ids() include it:
- **A. Once, at the position of its first mention** ✓ Recommended
- B. Multiple times, once per mention
- C. Once, at the position of its last mention
- D. Other (please describe)

**Why A:** The requirement says "in the order the reply first names them", implying each ID appears once at its first position. This matches citation conventions.

[Answer]:A

---

## Question 5: Case sensitivity in rule ID matching
When scanning the reply for rule IDs, should the regex matching be:
- **A. Case-sensitive (FIN-001 matches, fin-001 doesn't)** ✓ Recommended
- B. Case-insensitive (both FIN-001 and fin-001 match)
- C. Normalize the reply to uppercase first
- D. Other (please describe)

**Why A:** The handbook uses uppercase rule IDs consistently, the RULE_ID pattern expects `[A-Z]+`, and Gemini should maintain this format. The given `RULE_ID` regex in handbook_search.py already uses `[A-Z]` (uppercase only).

[Answer]:A

---

## Assumptions

Based on the code review, I'm assuming:

1. **The handbook format is stable:** Rules always start with `### **RULE-ID Title**` matching the RULE_ID_PATTERN.

2. **Chroma returns cosine distance:** The collection uses `"hnsw:space": "cosine"`, so query results contain cosine distances (0 = identical, 2 = opposite).

3. **TOP_K is respected:** Even if Chroma could return more, we limit to TOP_K=5 passages.

4. **Whitespace is stripped:** Rule text should have leading/trailing whitespace removed for clean display.

5. **The search never modifies the index:** The search() function only reads from the collection, never writes.

6. **Fake embedder in tests is deterministic:** The test fixture provides consistent vectors for reproducible test results.

Please confirm these assumptions are correct, or let me know what needs adjustment.
