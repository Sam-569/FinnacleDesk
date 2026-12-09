# Requirement Verification Questions — Module 1

Before I write the requirements, I need your answers to these questions.
Mark your choice by replacing `[ ]` with `[x]`, or write in "Other".

---

## Q1: What should `call_gemini()` return when Gemini's response has no text?

The response has a `.text` attribute. Very rarely it could be `None` or empty (for example if Gemini
returned a safety block). The docstring says return `""` in that case.

- [x] A. Return `""` for the reply, but still return the real token counts and duration. *(recommended — matches the docstring and keeps the caller from crashing)*
- [ ] B. Raise `GeminiAPIError` so the user sees the friendly error reply.
- [ ] C. Return a fixed string like `"(no reply from Gemini)"`.
- [ ] D. Other (please describe):

[Answer]:A

---

## Q2: Should the retry happen for *every* exception, or only for specific ones?

The rules say to use tenacity's `stop_after_attempt(3)` and `wait_exponential`. Tenacity can retry on
all exceptions (`retry=retry_if_exception_type(Exception)`) or on a subset.

- [x] A. Retry on every exception — keep it simple; if Gemini blows up for any reason, try again. *(recommended — the test raises a plain `RuntimeError`, so this is what the locked test expects)*
- [ ] B. Retry only on network errors (e.g., `httpx.HTTPError`).
- [ ] C. Retry only on `google.genai` API errors.
- [ ] D. Other (please describe):

[Answer]:A, At most 3 attempts in all, waiting 1, then 2 seconds (exponential backoff). Why: each wait doubles, so a busy Gemini gets time to recover while the employee still hears back within seconds.

---

## Q3: Where should the duration clock start and stop?

The returned `duration` measures how long the whole call (including any retries) took.

- [x] A. Start just before the first attempt and stop after the last attempt that either succeeds or gives up. *(recommended — covers all retry wait time too, so the student sees the real cost)*
- [ ] B. Start and stop around the single successful (or final) call only, excluding wait time.
- [ ] C. Other (please describe):

[Answer]:A,Start just before the first attempt and stop after the last attempt that either succeeds or gives up.

---

## Q4:Should each retry be logged?


[answer]: "No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings."
## Assumptions I am making

If any of these are wrong, let me know before I write the requirements.

1. **The `@traceable` decorator stays exactly as given.** I will not move, rename, or remove it.
2. **`pyproject.toml` versions stay as given.** The rules say to check PyPI if I think a version is wrong; I will do that before writing the execution plan.
3. **The retry decorator wraps an inner helper, not `call_gemini()` itself.** `call_gemini()` is already decorated with `@traceable`; stacking a `@retry` decorator on top of it would re-enter tracing on each retry, which would double-count tokens in LangSmith. The clean pattern is a small inner function that does the single attempt, decorated with `@retry`, called once from inside `call_gemini()`. This matches the locked tests because the fake client patches `genai.Client`, not the decorator.
4. **`MODEL_NAME = "gemini-3.5-flash-lite"` is used as given.** I will not change it, even if the model name looks unusual; the rules say follow the prompt exactly.
5. **No new files are needed** beyond `gemini_client.py` itself (and optionally one extra test file, which the rules allow).
