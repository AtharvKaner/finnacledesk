# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill the body of `call_gemini()`
**What:** Replace the `raise NotImplementedError(...)` line with the implementation.

**How:**
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Wrap the API call in a retry decorator from tenacity: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- Call `client.models.generate_content()` with the model, contents, and config
- Read token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
- Get the reply text from `response.text` (or empty string if None)
- Measure total elapsed time using `time.time()` before and after all attempts
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, catch the exception and raise `GeminiAPIError` with the last exception's message

**Why:** This is the only file that needs implementation. All other files are given and working.

## Tests to Run

### 1. Unit tests: `uv run pytest tests/test_module1.py`
**Purpose:** Verify the function behaves correctly with the fake Gemini client (no API key needed).

**Expected:** All 6 tests pass (the 7th "live" test is skipped without RUN_LIVE=1):
- Returns the answer text
- Returns real token counts from usage_metadata
- Sends the question and system instruction correctly
- Reports call duration
- Retries a single failure
- Gives up after 3 attempts

### 2. CLI test: `uv run ask.py "What is FinnacleDesk?" --as E012`
**Purpose:** Test the full flow with the real Gemini API.

**Expected:** JSON output with a reply and usage showing input_tokens, output_tokens, total_tokens all > 0.

### 3. Full validation: `uv run check.py`
**Purpose:** Verify all endpoints and integrations work.

**Expected:** All 7 checks pass, including the POST /api/chat endpoint test.

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and the locked test file remain as-is.
- **No configuration options:** The retry behavior (3 attempts, exponential backoff) is hardcoded as specified.
- **No logging:** Per your answer to Q4, the function stays silent—no log statements during retries.
- **No additional tests:** The existing tests are sufficient. If you want extra tests later, they go in a separate file.
