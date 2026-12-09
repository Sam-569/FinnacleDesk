# Module 2 Requirements: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance policy questions using the company handbook as the source of truth, not Gemini's training data. The system must show only verifiable rule IDs as sources, so the Finance team can audit every answer.

## Functional Requirements

### FR1: Parse handbook into searchable passages
The system splits the Finance handbook into 12 individual rule passages. Each passage contains the rule ID (e.g., FIN-001), the title (e.g., "Meals"), the rule's text (the paragraph under its heading, up to the next heading), and the full content formatted as `"{rule_id} {title}\n\n{text}"` for embedding.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that the saved handbook produces exactly 12 rules, each with valid structure and correct text boundaries (FIN-001's text includes "2,500" but not "FIN-003").

### FR2: Find closest passages by semantic similarity
When a user asks a question, the system embeds the question using Gemini's embedding model and queries the ChromaDB index to find the TOP_K (5) most relevant rule passages. Each result includes the rule's metadata and a similarity score from 0 to 1, calculated as `1 - cosine_distance` and clamped to stay in range. Results are ordered best match first.

**Test:** `test_the_closest_rule_comes_first()` verifies that a fake embedder pointing at FIN-003 returns FIN-003 first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, valid score range, and presence of all required fields.

### FR3: Show only verified rule IDs as sources
After Gemini replies using the handbook passages, the system extracts rule IDs from the reply and filters them to include only IDs that the search actually found. Made-up rule IDs (like FIN-099 when it doesn't exist in the handbook) are never shown as sources. The order matches the reply's first mention of each ID.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 and duplicate FIN-001 mentions result in only `["FIN-001"]` returned. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies end-to-end that citations contain only FIN-001, not the made-up FIN-099.

## Non-Functional Requirements

### NFR1: Use existing infrastructure
The implementation uses the given ChromaDB 1.5.9, Gemini embedding API (embedding-2 model), and the established patterns in `build_index.py` and `handler.py`. No library upgrades or new dependencies.

### NFR2: No API key exposure
Environment variables stay in `.env`. No code prints or logs API keys. The key check at Finish stage verifies this.

## Guardrails

### G1: Text boundaries prevent rule contamination
Each rule's text must stop at the next heading. If `split_into_rules()` allowed a rule to include the next rule's heading or content, the embeddings would mix different rules, causing incorrect search results. The regex `RULE_ID_PATTERN` identifies headings, and the implementation extracts text only between consecutive headings.

**Enforcement:** The test verifies that FIN-001's text excludes "FIN-003". Code splits at every heading match and assigns text from one heading to the start of the next.

### G2: Scores stay in valid range
Cosine distance should be 0 to 2, giving scores of 1 to -1 when subtracted from 1. However, floating point edge cases or Chroma internals could produce unusual values. Clamping to [0, 1] ensures the UI and confidence calculations always receive valid scores.

**Enforcement:** After computing `score = 1 - distance`, apply `max(0.0, min(1.0, score))` before storing in results.

### G3: Only real rule IDs become sources
If the system returned rule IDs that the search never found, the Finance team couldn't locate the source rule, breaking auditability. `found_rule_ids()` uses a whitelist approach: iterate through rule IDs in the reply, keeping only those whose rule_id appears in the passages list.

**Enforcement:** Extract rule IDs from the reply with the `RULE_ID` regex, then filter with `if any(p["rule_id"] == rule_id for p in passages)`. Made-up IDs fail this check and are excluded.

## Out of Scope
- Searching across multiple handbooks or external documents
- Reranking passages after retrieval
- Handling images or tables in the handbook
- Conversation history (Module 1 added the field but doesn't use it yet)
- Live index updates (the index is rebuilt from scratch by `build_index.py`)

## Testing Strategy
- **Unit tests:** `tests/test_module2.py` uses a saved handbook copy, fake embedder, and ephemeral Chroma collection, requiring no API key for the main tests.
- **Integration test:** The "live" test (marked `@pytest.mark.live`, skipped by default) uses the real index and API key to verify FIN-001 appears in the top 3 results for "What is my meal limit?"
- **CLI verification:** `ask.py` tests end-to-end that citations contain only real rule IDs and that made-up IDs like FIN-099 produce no citations.
- **Code quality:** `check.py` runs formatting, linting, and type checks.
