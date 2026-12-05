# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty or missing reply text
When Gemini returns a response object but `response.text` is empty or None, should we:

A. Return an empty string as the reply (treat it as valid)  
B. Retry, treating it as a failure  
C. Raise GeminiAPIError immediately without retrying  
D. Other (please describe)

**Recommended:** A - Return an empty string, because Gemini might legitimately have no response for certain inputs, and the response object itself is valid.

[Answer]:A

---

## Question 2: What exceptions trigger a retry?
Which exceptions from Gemini should cause a retry attempt (up to 3 total)?

A. All exceptions (network errors, 503 overload, 429 rate limit, etc.)  
B. Only specific transient errors (503, 429, network timeouts)  
C. No retries on any exception - fail immediately  
D. Other (please describe)

**Recommended:** A - Retry all exceptions, because the tests show `RuntimeError("503...")` being retried, and in a real desk any temporary failure should be retried.

[Answer]:A

---

## Question 3: Duration measurement
The `duration` field should measure:

A. Only the successful call time (not counting failed attempts)  
B. Total elapsed time including all retry attempts and wait times  
C. Sum of all attempt durations without the wait times between them  
D. Other (please describe)

**Recommended:** B - Total elapsed time, because the desk needs to know how long the employee actually waited for their answer.

[Answer]:B

---

## Question 4: Logging during retries
Should `call_gemini()` log retry attempts to help diagnose issues?

A. Yes - log each failure and retry attempt at INFO level  
B. Yes - log at DEBUG level only  
C. No - keep it silent, the desk handles errors  
D. Other (please describe)

**Recommended:** A - Log at INFO level, because the logger is already configured in gemini_client.py, and operators need visibility when Gemini is flaky.

[Answer]:C

---

## Question 5: GeminiAPIError message content
When all 3 attempts fail, the GeminiAPIError message should:

A. Include the last exception's message (e.g., "Gemini call failed after 3 attempts: 503 overload")  
B. Be a generic message only (e.g., "Gemini call failed after 3 attempts")  
C. Include all attempt error messages  
D. Other (please describe)

**Recommended:** A - Include the last exception message, so the logs show what actually went wrong.

[Answer]:A

---

## Assumptions

1. The `tenacity` library is already in `pyproject.toml` and will be used for retry logic.
2. The response object from `generate_content()` has `.text` for the answer and `.usage_metadata` with the token count fields.
3. The `@traceable` decorator expects `usage_metadata` in the returned dict with keys `input_tokens`, `output_tokens`, `total_tokens`.
4. All retry configuration (3 attempts, exponential backoff with multiplier=1, min=1, max=4) comes from the module prompt and will not be configurable.
5. The function signature and return dict structure are fixed by the docstring and cannot be changed.
