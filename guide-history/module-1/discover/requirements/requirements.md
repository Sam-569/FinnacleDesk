# Requirements — Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Gemini questions and show employees the answer with accurate token counts and cost tracking.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
`call_gemini()` creates a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` checks that the fake client receives the right model, contents, and config with `system_instruction`.

---

### FR2: Return the answer text
The function returns a dict with key `reply` containing the response's `.text` attribute. If `.text` is `None` or empty, return `""` instead (this keeps the caller from crashing).

**Test:** The locked test `test_it_returns_the_answer` checks that `call_gemini(...)["reply"]` equals the fake response's text.

---

### FR3: Return the real token counts
The function returns a dict with key `usage_metadata` containing:
- `input_tokens`: read from `response.usage_metadata.prompt_token_count`
- `output_tokens`: read from `response.usage_metadata.candidates_token_count`
- `total_tokens`: read from `response.usage_metadata.total_token_count`

The counts are never estimated, calculated, or invented. LangSmith's cost tracking depends on these exact numbers.

**Test:** The locked test `test_it_returns_the_real_token_counts` checks that the returned `usage_metadata` dict has all three keys with values read from the response.

---

### FR4: Return the call duration
The function returns a dict with key `duration` (a float or int) measuring the seconds the entire operation took, from just before the first attempt to just after the final attempt (including all retry wait time).

**Test:** The locked test `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

---

### FR5: Retry failed calls with exponential backoff
If the Gemini call raises any exception, retry it. Allow at most **3 attempts in all**, waiting 1 second before the second attempt and 2 seconds before the third (exponential backoff with `multiplier=1, min=1, max=4`). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

The retry logic goes on a small inner helper function that does the single API call, not on `call_gemini()` itself (which is already decorated with `@traceable`; stacking `@retry` on top would re-enter tracing on each attempt and double-count tokens).

**Test:** The locked test `test_a_failure_is_retried` gives the fake client a plan of `[RuntimeError, "ok"]` and checks that the call succeeds after 2 attempts total.

---

### FR6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with a short message describing the failure (e.g., `"Gemini API call failed after 3 attempts"`). The handler catches this and shows the employee a friendly reply.

**Test:** The locked test `test_it_gives_up_after_three_attempts` gives the fake client a plan of 5 consecutive `RuntimeError`s and checks that `call_gemini()` raises `GeminiAPIError` after exactly 3 attempts.

---

## Guardrails

### G1: The API key never leaves `.env`
The key is read from the environment with `os.getenv("GEMINI_API_KEY")`. It is never printed to the terminal, written to a log file, or included in any committed file.

**Enforcement:** Code reads `os.getenv(...)` only; no `print()`, `logger.info()`, or `open(..., "w")` statements involve the key. At Finish stage, the key check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) must find nothing.

---

### G2: The `@traceable` decorator stays as given
The existing `@traceable(run_type="llm", ...)` line above `call_gemini()` must not be moved, renamed, removed, or have another decorator stacked on top of it. LangSmith depends on this exact setup to record tokens and cost.

**Enforcement:** The diff for `gemini_client.py` shows changes only inside the function body (after the docstring), not to the decorator line.

---

### G3: Library versions stay as given in `pyproject.toml`
The dependencies (`google-genai`, `langsmith`, `tenacity`, etc.) and their versions in `pyproject.toml` are not changed.

**Enforcement:** `pyproject.toml` has no diff when the module is done.

---

### G4: No extra logging of retries or settings
The function does not add `logger.info()` or `logger.debug()` calls to announce retries or log the model name or token counts. The `@traceable` decorator already sends this data to LangSmith, and `handler.py` already logs the high-level result.

**Enforcement:** The diff for `gemini_client.py` shows no new `logger.*()` calls inside `call_gemini()`.

---

## Summary

This module delivers one piece: a working `call_gemini()` function that asks Gemini, retries on failure, returns the answer with real token counts and duration, and respects the given structure (decorator, imports, error type). All logic fits inside the function body in `gemini_client.py`; no other files change.
