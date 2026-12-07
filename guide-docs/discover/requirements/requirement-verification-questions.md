# Module 5: Requirements verification questions

Before writing the requirements, I need to clarify a few design choices. Each question has options A through D, plus "Other" if you have a different approach in mind.

## Question 1: Token validation error handling

When `check_token()` finds a malformed token (wrong number of parts, non-hex signature, etc.), what should it return for the claim_id and decision fields?

A. Empty strings `("invalid", "", "")` as the docstring states  
B. The partial values extracted before the error (e.g., if signature is bad but claim_id was readable)  
C. `None` values instead of empty strings  
D. Raise an exception instead of returning an outcome  
Other (please describe):

**Recommended: A** — The docstring is explicit: for "invalid", return empty strings. This keeps the interface simple and predictable.

[Answer]: A

---

## Question 2: Expired token information

When a token is expired, should `check_token()` still return the claim_id and decision from it?

A. Yes, return the claim_id and decision even though the token is expired  
B. No, return empty strings like for "invalid"  
C. Return claim_id but not decision  
D. Return decision but not claim_id  
Other (please describe):

**Recommended: A** — The test `test_an_expired_link_is_refused()` expects `("expired", "EXP-0035", "reject")`, so the claim and decision are returned even when expired. This lets the caller show what the link was for.

[Answer]: A

---

## Question 3: Token form validation order

In what order should `check_token()` validate the token?

A. Form validation (structure, regex) → signature check → expiry check  
B. Expiry check → signature check → form validation  
C. Signature check → expiry check → form validation  
D. All checks in parallel, return the first failure  
Other (please describe):

**Recommended: A** — Check the form first (cheap and safe), then the signature (prevents timing attacks on malformed input), then expiry. This follows the principle of failing fast on obviously bad input before doing cryptographic work.

[Answer]: A

---

## Question 4: Signature comparison timing safety

Where should we use `hmac.compare_digest()` for constant-time comparison?

A. Only when comparing the full token signature  
B. For all string comparisons in `check_token()` including claim_id format, decision value  
C. For signature comparison and also for the secret key comparison  
D. Only in tests, not in production code  
Other (please describe):

**Recommended: A** — Use `compare_digest` only for the signature comparison (the cryptographic secret). Regular `==` is fine for checking decision values ("approve" vs "reject") or regex patterns, as these aren't secrets and constant-time comparison isn't needed.

[Answer]: A

---

## Question 5: Database transaction isolation

The docstring says `record_decision()` doesn't commit. Should it start its own transaction level?

A. No, just execute the UPDATE; `approvals.py` manages BEGIN/COMMIT  
B. Yes, use a SAVEPOINT for nested transaction control  
C. Yes, explicitly BEGIN if not already in a transaction  
D. Use `isolation_level = "IMMEDIATE"` within the function  
Other (please describe):

**Recommended: A** — The docstring states "approvals.py runs this inside its own transaction." Looking at `approvals.py` line 212-224, it explicitly does `BEGIN IMMEDIATE` and `COMMIT`/`ROLLBACK`. Our function should just execute the UPDATE and return the row count.

[Answer]: A

---

## Question 6: Claim ID and decision format validation

What exact validation should `check_token()` perform on claim_id and decision?

A. Claim ID matches `EXP-\d+`, decision is exactly "approve" or "reject"  
B. Claim ID is any non-empty string, decision is any non-empty string  
C. Claim ID matches the regex in `approvals.py` (line 21), decision is in the DECISIONS dict  
D. No validation on these fields; only check signature and expiry  
Other (please describe):

**Recommended: A** — The docstring says "claim IDs look like EXP-0035, the decision is approve or reject". The test `test_a_badly_formed_token_is_refused()` includes `"EXP-0035.pay.1800172800." + "a" * 64` as a bad token (wrong decision), so we must validate both.

[Answer]: A

---

## Assumptions I'm making:

1. **Token structure**: Exactly 4 parts separated by dots: `claim_id.decision.expiry.signature`

2. **Signature format**: Exactly 64 lowercase hexadecimal characters (HMAC-SHA256 produces 32 bytes = 64 hex chars)

3. **Expiry comparison**: Token is expired if `now >= expires_at` (at or after, as the docstring states)

4. **UPDATE WHERE clause**: The guarded UPDATE is `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`

5. **Row count interpretation**: `cursor.rowcount == 1` means first click (success), `== 0` means already decided

6. **No logging in links.py**: Since `links.py` is "plain Python, no web code" and the given files handle logging, we won't add logging to these functions

Are these assumptions correct? Please note any corrections.

[Assumptions confirmed by student]: 
