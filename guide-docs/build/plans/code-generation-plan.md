# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule heading matches in the text
- [x] Store each match's start position, end position, rule_id (group 1), and title (group 2)
- [x] Loop through matches to extract text for each rule:
  - Text starts at current match's end position
  - Text ends at next match's start position (or end of text for last rule)
  - Strip leading and trailing whitespace from extracted text
- [x] Build dict for each rule with: rule_id, title, text, full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of rule dicts
- [x] Test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get the question vector
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Query with `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract from results dict: ids[0], distances[0], metadatas[0] (Chroma returns lists of lists)
- [x] Loop through the results, building a passage dict for each:
  - Get metadata fields: rule_id, title, text, source
  - Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
  - Build dict with all fields including score
- [x] Return list of passage dicts (already ordered best-first by Chroma)
- [x] Test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Create set of found rule IDs: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID mentions from the reply text
- [x] Create empty result list and a set to track IDs already added (for deduplication)
- [x] Loop through extracted IDs in order:
  - If ID is in found_ids and not yet in result, add it to result
- [x] Return the result list
- [x] Test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run all module tests together
- [x] Run: `uv run pytest tests/test_module2.py -v`
- [x] Verify: All 7 tests pass (6 unit tests + 1 live test skipped)

## Step 5: Build the index with real data
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with: "Rules indexed: 12"
- [x] Verify the chroma_data/ directory is created

## Step 6: Test with ask.py CLI - real rule
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify: Reply mentions FIN-001
- [x] Verify: Citations section lists FIN-001 (and possibly other rules the reply mentions)
- [x] Verify: Citations list does NOT contain any rule IDs the reply didn't mention

## Step 7: Test with ask.py CLI - made-up rule
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify: Reply handles the non-existent rule appropriately
- [x] Verify: Citations section does NOT list FIN-099
- [x] Verify: Either no citations shown, or only citations for real rules mentioned

## Step 8: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify: All checks pass (formatting, linting, type checking)
- [x] If any fail, fix the issues and re-run

## Step 9: Write test report
- [x] Document test results with actual output quotes
- [x] Summarize: all tests pass, build_index works, ask.py handles both cases correctly, check.py passes
- [x] Note any observations about search quality or edge cases
