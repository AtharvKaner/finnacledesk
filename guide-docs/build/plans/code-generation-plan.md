# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the inner function that makes one API call
- [x] Define an inner function `_make_call()` inside `call_gemini()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why an inner function:** Tenacity's retry decorator works best on a function it can call multiple times. This keeps the retry logic clean and separates it from duration measurement.

### Step 2: Add retry logic to the inner function
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

**Why this configuration:** Exactly 3 attempts with exponential backoff (1s, 2s, 4s max) as specified in the requirements. The retry happens on any exception.

### Step 3: Measure total duration
- [x] Record start time: `start_time = time.time()`
- [x] Place the call to `_make_call()` inside a try-except block
- [x] Calculate duration after the try-except: `duration = time.time() - start_time`

**Why here:** This captures the total time including all retries and waits, which is what FR5 requires.

### Step 4: Extract the response data
- [x] Get the reply text: `reply = response.text if response.text else ""`
- [x] Read token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why this structure:** The tests verify these exact field mappings, and an empty string is valid per your answer to Q1.

### Step 5: Return the result dict
- [x] Build and return: `{"reply": reply, "usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}, "duration": duration}`

**Why this structure:** Matches the docstring's return specification and what `@traceable` expects for LangSmith.

### Step 6: Handle exhausted retries
- [x] In the except block, catch the exception from tenacity (it wraps the original after 3 failures)
- [x] Extract the last exception's message
- [x] Raise `GeminiAPIError(f"Gemini call failed after 3 attempts: {last_error_message}")`

**Why include the error message:** Per your answer to Q5, the message should include details from the last failure for debugging.

## Post-Implementation Verification

### Check 1: Run unit tests
- [x] Execute `uv run pytest tests/test_module1.py`
- [x] Verify all 6 tests pass and 1 is skipped
- [x] Quote the summary line in the stop message

### Check 2: Test with real API
- [x] Execute `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the output contains a reply and usage with token counts > 0
- [x] Quote the usage section in the stop message

### Check 3: Run full validation
- [x] Execute `uv run check.py`
- [x] Verify all 7 checks pass
- [x] Quote each PASS line in the stop message
