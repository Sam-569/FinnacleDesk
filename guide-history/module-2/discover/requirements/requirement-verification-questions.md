# Module 2: Requirements Verification Questions

## Question 1: Rule text boundaries
When extracting a rule's text, should leading and trailing whitespace be stripped from the text?

A. Yes, strip leading and trailing whitespace (recommended)  
B. No, keep all whitespace exactly as it appears  
C. Strip leading whitespace only  
D. Other (please describe)

**Recommendation:** A - This keeps the passages clean and consistent for embedding.

**Reasoning:** The test checks that FIN-001's text includes "2,500" and doesn't include "FIN-003", confirming the text is the paragraph between headings. Stripping whitespace is standard practice.

[Answer]:A

---

## Question 2: Chroma query results
When Chroma's query() returns results, should we handle cases where it returns fewer than TOP_K passages (for example, if the collection has fewer rules)?

A. Yes, return whatever Chroma gives us, even if less than TOP_K (recommended)  
B. No, raise an error if we get fewer than TOP_K  
C. Pad with empty results to always return exactly TOP_K  
D. Other (please describe)

**Recommendation:** A - The index might be small during testing, and returning available results is more robust.

**Reasoning:** The test fixture has only 4 rules but TOP_K is 5. The test checks `len(passages) <= handbook_search.TOP_K`, confirming we should return what we find.

[Answer]:A

---

## Question 3: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, should we match them case-sensitively?

A. Yes, only uppercase IDs like FIN-001 (recommended)  
B. No, match case-insensitively (fin-001, FIN-001, Fin-001 all match)  
C. Match only the pattern, then normalize to uppercase  
D. Other (please describe)

**Recommendation:** A - The RULE_ID pattern is `\b[A-Z]+-\d{3}\b`, which only matches uppercase letters.

**Reasoning:** The handbook uses uppercase consistently (FIN-001, AUTO-001, HR-017), and the regex requires capital letters.

[Answer]:A

---

## Question 4: Rule ID ordering in found_rule_ids()
When the reply mentions the same rule ID multiple times, should it appear once or multiple times in the returned list?

A. Once only, at the position of its first mention (recommended)  
B. Multiple times, once per mention  
C. Once, at the position of its last mention  
D. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", and showing each source once is clearer.

**Reasoning:** The test has "FIN-001, meals are covered (FIN-001)" and expects `["FIN-001"]`, confirming we return each ID once.

[Answer]:A

---

## Question 5: Cosine distance to score conversion
If Chroma returns a negative distance or a distance greater than 2.0 (edge cases), should we clamp the score to [0, 1]?

A. Yes, clamp to ensure score stays in [0, 1] range (recommended)  
B. No, let it go outside [0, 1] if the distance is unusual  
C. Raise an error if distance is outside expected range  
D. Other (please describe)

**Recommendation:** A - The requirement states the score is "from 0 to 1", so clamping handles any numerical edge cases.

**Reasoning:** Cosine distance should be 0 to 2, but floating point arithmetic or Chroma internals might produce edge cases. Clamping is defensive and matches the requirement.

[Answer]:A

---

## Assumptions

1. **Full content format**: The `full_content` field should be `"{rule_id} {title}\n\n{text}"` as shown in the test, which checks `meals["full_content"].startswith("FIN-001 Meals")`.

2. **Empty passages handling**: If `split_into_rules()` finds no rules (no matches for RULE_ID_PATTERN), it returns an empty list, and `build_index.py` will exit with an error message already in place.

3. **Chroma query format**: Chroma's `query()` method with `query_embeddings` parameter returns a dict with keys like 'ids', 'distances', 'metadatas', 'documents' as lists of lists (one list per query).

4. **Rule ID extraction**: We use the given `RULE_ID` regex pattern `r"\b[A-Z]+-\d{3}\b"` from `handbook_search.py` to find rule IDs in the reply text.

5. **Passage metadata**: The search results should include all metadata fields that `build_index.py` stores: rule_id, title, text, and source.
