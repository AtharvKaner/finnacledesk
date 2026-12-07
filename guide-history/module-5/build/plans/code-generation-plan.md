# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement `sign()` function
- [x] Create HMAC object with `hmac.HMAC(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `.hexdigest()` to get the 64 lowercase hex characters
- [x] Remove the `NotImplementedError` line

## Step 3: Implement `make_token()` function
- [x] Join the first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `signature = sign(payload, key)` to get the HMAC signature
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Remove the `NotImplementedError` line

## Step 4: Implement `check_token()` function - Structure validation
- [x] Split the token on dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts: if not, return `("invalid", "", "")`
- [x] Extract the parts: `claim_id, decision, expiry_str, provided_sig = parts`

## Step 5: Implement `check_token()` function - Format validation
- [x] Validate claim_id matches `EXP-\d+` pattern using a regex or manual check
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is all digits
- [x] Validate provided_sig is exactly 64 hex characters (all chars in "0-9a-f")
- [x] If any validation fails, return `("invalid", "", "")`

## Step 6: Implement `check_token()` function - Signature verification
- [x] Reconstruct the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Generate expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 7: Implement `check_token()` function - Expiry check
- [x] Convert expiry_str to int: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Remove the `NotImplementedError` line

## Step 8: Implement `record_decision()` function
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Use `cursor = conn.execute(sql, (new_status, claim_id))`
- [x] Check the row count: `return cursor.rowcount == 1`
- [x] Remove the `NotImplementedError` line

## Step 9: Run tests after each function
- [x] After Step 2-3: Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex -v`
- [x] After Step 3: Run `uv run pytest tests/test_module5.py::test_a_good_link_works -v`
- [x] After Step 7: Run `uv run pytest tests/test_module5.py -k check_token -v`
- [x] After Step 8: Run `uv run pytest tests/test_module5.py -v` (all tests)

## Step 10: Final verification
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
- [x] Run `uv run check.py` and confirm all checks pass
