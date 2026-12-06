# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all heading matches
- [x] Convert matches to list to access positions
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each rule, slice text from end of current heading to start of next heading (or EOF)
- [x] Strip whitespace from the sliced text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list
- [x] Run tests: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement search() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract ids, metadatas, and distances from query results (handle list-of-lists structure)
- [x] Loop through results, building passage dicts
- [x] For each passage, extract rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Add score to passage dict
- [x] Return list of passage dicts
- [x] Run tests: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Build set of rule_ids from passages list for O(1) lookup
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Loop through found IDs in order, filtering to keep only those in passages set
- [x] Use a seen set to deduplicate (keep only first mention of each ID)
- [x] Build result list maintaining order of first mention
- [x] Return list of verified rule IDs
- [x] Run tests: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run tests: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run all unit tests
- [x] Run full test suite: `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test skipped)
- [x] Check for any warnings or issues in test output

## Step 5: Build the handbook index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created
- [x] Verify no errors during download, embedding, or storage

## Step 6: Test with ask.py CLI
- [ ] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify reply mentions FIN-001
- [ ] Verify citations array contains FIN-001
- [ ] Verify citations contain only rules mentioned in the reply
- [ ] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify no citation for FIN-099 appears (hallucinated ID filtered out)
- [ ] Verify confidence level is "unsure" or reply states it doesn't exist

## Step 7: Run final validation
- [ ] Run: `uv run check.py`
- [ ] Verify all 8 checks pass
- [ ] Confirm "Handbook Index (Module 2)" check passes
- [ ] Review any failures and fix before completion

## Step 8: Final verification
- [ ] Review all three implemented functions for code clarity
- [ ] Verify no changes were made to locked/given files
- [ ] Confirm all test output has been captured for the student
- [ ] Update guide-state.md to reflect completion
