# Code Generation Plan — Module 1: The Gemini Call

## Implementation Steps

### File: `gemini_client.py`

- [x] **Step 1:** Define the inner helper function `_make_call()` inside `call_gemini()` that:
  - Creates a Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Creates the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Calls the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Returns the response object

- [x] **Step 2:** Decorate `_make_call()` with tenacity's `@retry`:
  - `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), retry=retry_if_exception_type(Exception))`
  - Import `retry_if_exception_type` from tenacity at the top of the file

- [x] **Step 3:** Measure the full duration:
  - Capture `start_time = time.time()` before calling `_make_call()`
  - Call `response = _make_call()` (this includes all retries)
  - Capture `end_time = time.time()` after the call
  - Calculate `duration = end_time - start_time`

- [x] **Step 4:** Extract the reply text:
  - Get `reply = response.text if response.text else ""`
  - This handles the case where `.text` is `None` or empty

- [x] **Step 5:** Extract the token counts:
  - Read `response.usage_metadata.prompt_token_count` → `input_tokens`
  - Read `response.usage_metadata.candidates_token_count` → `output_tokens`
  - Read `response.usage_metadata.total_token_count` → `total_tokens`
  - Build the dict: `usage_metadata = {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

- [x] **Step 6:** Return the complete dict:
  - `return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

- [x] **Step 7:** Wrap the whole operation in try/except to catch any final exception after 3 retries:
  - Catch the exception after tenacity gives up
  - Raise `GeminiAPIError("Gemini API call failed after 3 attempts")` with a short message

---

## Verification After Implementation

After ticking all checkboxes above:

- [x] Run `uv run pytest tests/test_module1.py` — all tests pass (live test skipped)
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` — prints reply with real token counts
- [x] Run `uv run check.py` — all lines PASS

---

## Notes

- The `@retry` decorator goes on `_make_call()`, **not** on `call_gemini()` itself (which already has `@traceable`)
- No logging statements inside `call_gemini()` (Q4 answer: no extra logging)
- The `@traceable` line above `call_gemini()` stays exactly as given
- Import `retry_if_exception_type` from tenacity (it's not imported yet but `retry`, `stop_after_attempt`, `wait_exponential` already are)
