# Execution Plan — Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of `call_gemini(message_text, system_instruction)` with the complete implementation:
- Create an inner helper function `_make_call()` that creates the Gemini client and calls `generate_content()` once
- Decorate the helper with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), retry=retry_if_exception_type(Exception))`
- Measure duration with `time.time()` before and after calling the helper
- Extract `reply` from `response.text` (or `""` if None/empty)
- Extract token counts from `response.usage_metadata` into the dict format handler.py expects
- Return `{"reply": ..., "usage_metadata": {...}, "duration": ...}`
- Let the final exception after 3 attempts bubble up, then catch it and raise `GeminiAPIError` with a short message

**Why this order:** This is the only file that changes. Everything else is given and working.

---

## Tests to Write

No new test files are needed. The locked tests in `tests/test_module1.py` cover all requirements:
- `test_it_returns_the_answer` — checks the reply
- `test_it_returns_the_real_token_counts` — checks token counts are read from response
- `test_it_sends_the_question_and_the_instruction` — checks API call structure
- `test_it_reports_how_long_the_call_took` — checks duration
- `test_a_failure_is_retried` — checks retry on first failure
- `test_it_gives_up_after_three_attempts` — checks 3 attempts max
- `test_live_gemini_answers` — live test with real API (skipped by default)

After implementation, run:
1. `uv run pytest tests/test_module1.py` (all tests pass, live skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` (prints reply and real token usage)
3. `uv run check.py` (all PASS)

---

## What We Will NOT Do

- **No changes** to `handler.py`, `main.py`, `ask.py`, `check.py`, `tests/test_module1.py`, or `ui/`
- **No changes** to `pyproject.toml` (library versions stay as given)
- **No new test files** (optional but not needed; locked tests are complete)
- **No logging** inside `call_gemini()` (the `@traceable` decorator and `handler.py` already log)
- **No changes** to the `@traceable` line above `call_gemini()`
- **No changes** to `MODEL_NAME`, `GeminiAPIError`, or the imports at the top of `gemini_client.py`

---

## Summary

One file changes (`gemini_client.py`), one function body is filled (`call_gemini()`). The implementation uses an inner helper with `@retry` to avoid stacking decorators. After coding, three commands verify success: pytest, ask.py with real Gemini, and check.py.
