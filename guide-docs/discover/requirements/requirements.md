# Module 5: Requirements

## Goal

Implement four security functions in `links.py` that enable the manager to approve or reject expense claims through signed links. The links cannot be forged, and only the first decision is recorded even if the manager clicks multiple times.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload using the secret key, returning exactly 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the expected 64-character hex string. Different payloads and different keys produce different signatures.

### FR2: Signed token creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token starts with `"EXP-0035.approve."`, has exactly 3 dots, and passes validation in `check_token()`.

### FR3: Token validation with tamper detection
`check_token(token, key, now)` validates a token's structure, signature, and expiry, returning `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

- **Invalid tokens**: Wrong structure (not 4 parts), malformed claim_id (not `EXP-\d+`), wrong decision (not "approve" or "reject"), non-numeric expiry, non-hex signature (not 64 hex chars), or signature mismatch. Returns `("invalid", "", "")`.
- **Expired tokens**: Signature is valid but `now >= expires_at`. Returns `("expired", claim_id, decision)`.
- **Valid tokens**: All checks pass. Returns `("ok", claim_id, decision)`.

**Test:** A good token returns "ok". Changing any character in the token (claim_id, decision, expiry, or signature) returns "invalid". A token signed with a different key returns "invalid". A token with `now >= expires_at` returns "expired".

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim's status is still `"manager_review"`. Returns `True` if this click was first (a row was updated), `False` if the claim was already decided.

Uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count (`cursor.rowcount`) determines the return value.

**Test:** Insert a claim with `status = 'manager_review'`. Call `record_decision()` once and verify it returns `True` and the status changes to the new value. Call it again with a different status and verify it returns `False` and the status is unchanged.

## Guardrails

### G1: Timing-safe signature comparison
Signature comparison uses `hmac.compare_digest()`, never `==`, to prevent timing attacks that could reveal how much of a forged signature is correct.

**Enforced by:** `check_token()` calls `hmac.compare_digest(expected_sig, provided_sig)` when comparing signatures.

**Test:** Code review confirms `compare_digest` is used. All signature validation tests pass.

### G2: Atomic first-click guarantee
The database UPDATE uses a WHERE clause that includes `status = 'manager_review'`, ensuring that two simultaneous clicks cannot both succeed. No separate read-then-write pattern.

**Enforced by:** `record_decision()` executes a single UPDATE with the guard in the WHERE clause. The row count reveals whether this click was first.

**Test:** Set up a claim with `status = 'manager_review'`. Call `record_decision()` twice with different new_status values. The first returns `True`, the second returns `False`, and the final status matches the first call.

### G3: Transaction boundary respect
`record_decision()` does not call `commit()` or `rollback()`. The caller (`approvals.py`) manages the transaction.

**Enforced by:** `record_decision()` contains no `.commit()` or `.rollback()` calls.

**Test:** Code review confirms no commit/rollback. The test `test_the_first_click_records_the_decision()` verifies the function works without committing.

### G4: Secret key confidentiality
The secret key is never logged, printed, or included in error messages. It exists only in `data/approval.key` and is passed as a parameter.

**Enforced by:** `links.py` has no print, log, or file I/O statements. The key is a parameter, not a global.

**Test:** Code review confirms no print/log statements. The key file `data/approval.key` is in `.gitignore` and never staged for commit.

## Out of Scope

- Key generation or storage (handled by `approvals.py`)
- Link expiry scheduling or timezone handling (handled by `approvals.py`)
- Web page rendering or HTTP request handling (handled by `approval_pages.py`)
- Database schema changes or migrations
- Logging or monitoring (handled by calling code)
