# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What:** Fill the function that parses cleaned handbook text into 12 rule passages

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all headings with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text from end of one heading to start of next (or EOF)
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Lines affected:** Approximately 10-15 lines inside the function body

---

### 2. `handbook_search.py` - Implement `search()`
**What:** Query the Chroma collection and return TOP_K passages with scores

**Changes:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract `ids`, `metadatas`, and `distances` from results
- For each result, build a dict with metadata fields plus `score = max(0.0, min(1.0, 1 - distance))`
- Return list of passage dicts

**Lines affected:** Approximately 15-20 lines inside the function body

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What:** Extract rule IDs from reply that are present in passages

**Changes:**
- Build a set of rule_ids from passages for fast lookup
- Use `RULE_ID.findall(reply)` to extract all IDs mentioned in the reply
- Filter to keep only IDs in the passages set
- Preserve order of first mention (use dict or seen set to deduplicate)
- Return list of verified IDs

**Lines affected:** Approximately 8-10 lines inside the function body

---

## Tests to Write

**None required** - The locked test file `tests/test_module2.py` already provides complete coverage:
- `test_the_handbook_splits_into_its_12_rules()` - Verifies 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - Verifies structure and boundaries
- `test_the_closest_rule_comes_first()` - Verifies search ranking
- `test_passages_are_best_first_with_all_their_fields()` - Verifies score and fields
- `test_only_rule_ids_the_search_found_are_kept()` - Verifies filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - Verifies integration
- `test_live_the_meal_question_finds_fin_001()` - Live test (manual)

If needed, additional tests can be added in a separate file (e.g., `tests/test_module2_extra.py`), but the existing tests should be sufficient.

---

## Tests to Run

### During development:
```bash
uv run pytest tests/test_module2.py -v
```

### After completion:
```bash
# 1. All unit tests
uv run pytest tests/test_module2.py

# 2. Build the index
uv run build_index.py

# 3. Test meal limit question
uv run ask.py "What is my meal limit?" --as E012

# 4. Test hallucinated rule ID
uv run ask.py "What does rule FIN-099 say?" --as E012

# 5. Run all checks
uv run check.py
```

---

## What Will NOT Be Done

### No changes to:
- ✗ `handler.py` - Already integrates handbook search correctly
- ✗ `main.py` - API endpoints are unchanged
- ✗ `ui/` directory - Frontend is complete
- ✗ `tests/test_module2.py` - Locked test file
- ✗ Download/embedding logic in `build_index.py` - Given helpers work correctly
- ✗ `open_collection()` and `embed_question()` in `handbook_search.py` - Given helpers
- ✗ `gemini_client.py` - AI client unchanged
- ✗ `.env` or configuration files - Keys already set up

### No new features:
- ✗ No caching of search results
- ✗ No query expansion or reranking
- ✗ No additional embedding models
- ✗ No search analytics or logging beyond what exists

---

## Implementation Order

1. **Split rules** - Implement `split_into_rules()` and verify with first two tests
2. **Search passages** - Implement `search()` and verify with search tests
3. **Filter IDs** - Implement `found_rule_ids()` and verify with filtering tests
4. **Build index** - Run `build_index.py` to create the actual Chroma collection
5. **End-to-end tests** - Test through `ask.py` CLI with real questions
6. **Final validation** - Run `check.py` to verify complete setup

This order allows testing each function independently before moving to integration.

---

## Estimated Scope

**Lines of code to write:** ~40 lines total across 3 functions  
**Existing code unchanged:** ~600 lines  
**Test coverage:** 7 existing tests (6 run by default, 1 manual live test)

This is a small, focused module implementing three well-defined functions that plug into existing infrastructure.
