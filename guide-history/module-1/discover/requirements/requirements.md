# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to reliably call Google's Gemini API and return the answer with accurate token counts. The function must retry transient failures and report total call duration.

## Functional Requirements

### FR1: Call Gemini API correctly
`call_gemini()` creates a Gemini client with the API key from the environment variable `GEMINI_API_KEY`, then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**How tested:** The test `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are set correctly.

### FR2: Return accurate token counts
The function reads token counts from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them in a dict as `input_tokens`, `output_tokens`, `total_tokens`. Token counts are never estimated or invented.

**How tested:** The test `test_it_returns_the_real_token_counts` checks that the returned counts match the response's `usage_metadata` exactly.

### FR3: Return the answer text
The function returns the response's `.text` as the `reply` field. If the text is empty or None, an empty string is returned (this is treated as a valid response).

**How tested:** The test `test_it_returns_the_answer` verifies the reply matches `response.text`.

### FR4: Retry transient failures
If the API call raises any exception, the function retries up to 3 attempts total with exponential backoff (wait times: 1s, 2s, 4s). After 3 failed attempts, it raises `GeminiAPIError` with a message that includes the last exception's message.

**How tested:** 
- `test_a_failure_is_retried` verifies a single failure is retried and succeeds on the second attempt.
- `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

### FR5: Report total duration
The function measures and returns the total elapsed time for the call, including all retry attempts and wait times between them, in seconds as a float.

**How tested:** The test `test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` only. The key is never printed to logs, console output, or written to any file.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` only. No print, log, or write statements involve the key. The final key check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) verifies no key appears in staged files.

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith receives token counts and calculates costs correctly.

**How enforced:** No modification to the `@traceable` line. The returned dict includes `usage_metadata` with the exact structure LangSmith expects.

### G3: No changes to given files
Only `gemini_client.py` is modified (specifically, only the body of `call_gemini()` is filled in). The imports, constants, error class, decorator, and all other files remain unchanged.

**How enforced:** Manual review before commit. The locked test file `tests/test_module1.py` is not changed.

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts > 0
3. `uv run check.py` passes all checks
