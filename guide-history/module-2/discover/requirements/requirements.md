# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The system must find relevant handbook rules, provide them as context to Gemini, and show only verified sources so the Finance team can audit every answer.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the Finance handbook into 12 individual rule passages, each identified by its rule ID (e.g., FIN-001, AUTO-001).

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from after its heading to the start of the next heading (or end of file), with whitespace trimmed.

**Output:** A list of dicts, each with:
- `rule_id`: "FIN-001"
- `title`: "Meals"  
- `text`: The rule's paragraph content only (no heading)
- `full_content`: f"{rule_id} {title}\n\n{text}" (the text that gets embedded)

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has "Meals" as title, "2,500" in its text, and no "FIN-003" (proving it stops at the next heading).

---

### FR2: Find relevant passages by semantic similarity
**What:** Given a question, return the TOP_K=5 most relevant handbook passages, ranked by how closely they match the question's meaning.

**How:** The `search()` function:
1. Calls `embed_question()` to convert the question into a vector
2. Calls `open_collection()` to access the Chroma index
3. Queries Chroma with `n_results=TOP_K` to get the closest passages
4. Converts each result into a dict with the passage's metadata plus a `score`

**Score calculation:** Chroma returns cosine distance (0 = identical, 2 = opposite). The score is `1 - distance`, clamped between 0.0 and 1.0 to handle any edge cases.

**Output:** List of up to 5 dicts, best match first, each with: `rule_id`, `title`, `text`, `source`, `score`.

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder that makes the question vector point at FIN-003, verifying it appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, 0 ≤ score ≤ 1, and all required fields present.

---

### FR3: Show only verified rule IDs as sources
**What:** Extract rule IDs that the reply mentions AND that the search actually found, preventing hallucinated rule IDs like FIN-099 from appearing as citations.

**How:** The `found_rule_ids()` function:
1. Scans the reply with the `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all mentioned IDs
2. Keeps only IDs that appear in the passages list (by checking `passage["rule_id"]`)
3. Returns them in order of first mention, with each ID appearing once

**Output:** List of strings like `["FIN-001", "FIN-003"]`

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001 (twice), with passages containing only FIN-001 and FIN-003. The result is `["FIN-001"]` only. `test_a_made_up_rule_is_never_shown_as_a_source()` integrates with the handler: Gemini's reply cites FIN-001 and FIN-099, but only FIN-001 appears in citations.

---

## Guardrails

### G1: No rule text leakage
**Risk:** One rule accidentally including the next rule's content makes answers cite wrong rules.

**Enforcement:** The splitting logic must stop each rule's text exactly at the start of the next heading. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text contains "2,500" (from its own content) but NOT "FIN-003" (the next rule's ID).

### G2: No hallucinated sources  
**Risk:** Gemini invents plausible-sounding rule IDs (FIN-099) that don't exist, misleading the Finance team.

**Enforcement:** `found_rule_ids()` acts as a filter, never returning an ID unless it's in the passages list from the search. No AI call is involved—this is plain Python string matching. The test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that FIN-099 (mentioned in the reply but not in passages) never appears as a citation.

### G3: Score accuracy
**Risk:** Invalid scores (negative or > 1.0) break the confidence calculation.

**Enforcement:** Score is calculated as `max(0.0, min(1.0, 1 - distance))` to clamp within bounds. The test `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

## Non-Functional Requirements

### NFR1: Use existing infrastructure
- Use the given `RULE_ID_PATTERN` regex in build_index.py
- Use `open_collection()` and `embed_question()` helpers unchanged
- Keep ChromaDB at version 1.5.9 as pinned
- No changes to handler.py, main.py, or the locked test file

### NFR2: No API key exposure
- Never print or log the contents of `.env`
- The tests use fake embedders and throwaway indices to avoid requiring keys

---

## Success Criteria

Module 2 is complete when:

1. ✅ `uv run pytest tests/test_module2.py` - All tests pass (live test skipped without RUN_LIVE=1)
2. ✅ `uv run build_index.py` - Ends with "Rules indexed: 12"  
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` - Reply cites FIN-001, citations list only rules mentioned in reply
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099 shown
5. ✅ `uv run check.py` - Every line passes

All success criteria will be verified with actual command output, not from memory or expectation.
