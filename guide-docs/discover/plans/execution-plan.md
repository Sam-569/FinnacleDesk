# Module 2 Execution Plan

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Use the given `RULE_ID_PATTERN` to find all rule headings in the cleaned handbook text
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, extract text from the end of its heading to the start of the next heading (or end of file for the last rule)
- Strip leading and trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Testing:** Verified by `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`

---

### 2. `handbook_search.py` - Implement `search()`
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract the results (ids, distances, metadatas) from the query response
- For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Build a dict for each passage with: rule_id, title, text, source (from metadata), and score
- Return the list of passages (already in best-first order from Chroma)

**Testing:** Verified by `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`

**Changes:**
- Use the given `RULE_ID` regex pattern to find all rule ID mentions in the reply
- Create a set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- Iterate through the rule IDs found in the reply (in order of appearance)
- Keep only IDs that are in the found_ids set
- Return each ID once (skip duplicates using a set to track what we've already added)

**Testing:** Verified by `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()`

---

## Files That Will Not Change

- `handler.py` - Already calls `search()` and `found_rule_ids()`, traces the search, and builds citations
- `gemini_client.py` - Module 1 Gemini API wrapper
- `main.py`, `ui/` - Web server and interface from Module 1
- `tests/test_module2.py` - Locked test file
- `.env` - Environment variables and API keys
- `pyproject.toml` - Dependencies (chromadb pinned at 1.5.9)
- `handbook/finance-policy.md` - Saved handbook copy for offline testing

---

## Tests to Write

No additional tests required. The locked `tests/test_module2.py` provides complete coverage:
- Splitting: 2 tests
- Searching: 2 tests
- Filtering IDs: 2 tests
- Live integration: 1 test (skipped unless RUN_LIVE=1)

If desired, additional tests can be added in a new file `tests/test_module2_extra.py`, but the core requirements are fully tested.

---

## Order of Implementation

1. **First:** Implement `split_into_rules()` in `build_index.py`
   - Run: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
   - Run: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

2. **Second:** Implement `search()` in `handbook_search.py`
   - Run: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
   - Run: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

3. **Third:** Implement `found_rule_ids()` in `handbook_search.py`
   - Run: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
   - Run: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

4. **Finally:** Run full verification
   - Run: `uv run pytest tests/test_module2.py` (all tests)
   - Run: `uv run build_index.py` (should output "Rules indexed: 12")
   - Run: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
   - Run: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no citation)
   - Run: `uv run check.py` (all checks pass)

---

## What We Will NOT Do

- Change the download or embedding logic in `build_index.py`
- Modify `open_collection()` or `embed_question()` in `handbook_search.py`
- Alter `handler.py`'s citation building or confidence scoring
- Add reranking, hybrid search, or query expansion
- Support multiple handbooks or dynamic index updates
- Handle images or tables in the handbook
- Upgrade ChromaDB or other dependencies
