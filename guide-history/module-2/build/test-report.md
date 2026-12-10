# Module 2: Test Report

## Summary
All tests pass. The three RAG functions (`split_into_rules()`, `search()`, `found_rule_ids()`) work correctly, the index builds successfully, and the desk answers questions using handbook context while filtering out made-up rule IDs.

## Unit Tests - pytest

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** 6 passed, 1 skipped

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\bhaga\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 2.04s =========================
```

**Analysis:** All unit tests pass. The live test is correctly skipped (no RUN_LIVE=1 set). Tests verify:
- Handbook splits into 12 rules with correct structure
- Each rule has rule_id, title, text, and full_content in the correct format
- Search returns passages in best-first order with scores between 0 and 1
- Only rule IDs found by the search are returned, in reply order, without duplicates
- Made-up rule IDs like FIN-099 are filtered out

## Index Building

**Command:** `uv run build_index.py`

**Final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Analysis:** Index building succeeds. Downloaded the handbook (3,916 characters), generated 12 embeddings via Gemini API, and stored them in ChromaDB. The output correctly shows "Rules indexed: 12" as required.

## CLI Test 1: Real Rule Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply excerpt:**
```json
{
  "reply": "Based on FIN-001, your meal limit depends on your grade (which is set out in HR-017):\n\n* Grade 1: ₹1,500 per meal\n* Grade 2: ₹2,000 per meal\n* Grade 3: ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Analysis:** ✓ Correct behavior
- Reply mentions both FIN-001 (in the handbook) and HR-017 (also real, referenced by FIN-001)
- Citations list shows only FIN-001 (which the reply explicitly mentioned)
- HR-017 is not in citations because the search didn't return it (it only appears as a reference within FIN-001's text)
- Confidence is "verified" with score 0.72 (above the 0.7 threshold)
- Search found 5 passages with best match 0.72

## CLI Test 2: Made-Up Rule

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply excerpt:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** ✓ Correct behavior
- Reply correctly states FIN-099 is not covered
- **No citations key present** in the response (no made-up rules shown as sources)
- Confidence is "unsure" because no rule was cited
- Search still returned 5 passages (best match 0.75) but Gemini correctly didn't find FIN-099 in them
- The guardrail works: made-up rule IDs never appear as sources

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** 8/8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All system checks pass:
- Environment variables configured
- All API routes working (/, /api/employees, /api/chat)
- Gemini API responding
- LangSmith tracing configured
- Handler returns expected structure
- Handbook index exists

## Observations

### RAG Quality
The semantic search works well. For "What is my meal limit?", the best passage (FIN-001) scored 0.72, which handler.py marks as "verified" (≥0.7). The desk found the right rule even though the question uses different words than the handbook.

### Source Filtering
The `found_rule_ids()` function correctly implements the whitelist approach:
- Real rule IDs in the reply → included in citations
- Made-up rule IDs in the reply → filtered out
- Duplicate mentions → deduplicated
- Order preserved from the reply

### Edge Case Handling
The system handles edge cases gracefully:
- Made-up rules: Gemini says the handbook doesn't cover them
- Rules referenced but not found: HR-017 mentioned in reply but not in search results = not cited
- Multiple mentions: Same rule mentioned twice counts once

## Conclusion
All five success criteria met:
1. ✓ `pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `build_index.py` ends with "Rules indexed: 12"
3. ✓ Meal limit question cites FIN-001 only
4. ✓ FIN-099 question shows no citations
5. ✓ `check.py` passes all 8 checks

The RAG implementation is complete and working correctly.
