# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()`: HMAC-SHA256 signature generation
- `make_token()`: Token assembly  
- `check_token()`: Token validation with tamper detection
- `record_decision()`: Atomic first-click-wins database update

**Order of implementation:**
1. `sign()` first (foundation for the others)
2. `make_token()` second (uses `sign()`)
3. `check_token()` third (validates what `make_token()` creates)
4. `record_decision()` last (independent of the token functions)

## Tests to run

### During implementation
- `uv run pytest tests/test_module5.py -v` after each function to verify it works

### Final verification (success criteria)
1. `uv run pytest tests/test_module5.py` — all Module 5 tests pass
2. `uv run pytest` — all tests from earlier modules still pass
3. `uv run approvals.py list` — shows waiting claim with Approve/Reject links
4. `uv run approvals.py decide "<approve link>"` — prints "Decision recorded: approved", second run prints "Decision already recorded"
5. `uv run check.py` — all lines pass

## What we will not do

- **No changes to given files**: `approvals.py`, `approval_pages.py`, `tests/test_module5.py` remain untouched
- **No new database tables or schema changes**: use the existing `claims` table structure
- **No web framework code**: `links.py` is plain Python with no FastAPI imports
- **No key generation or file I/O**: the secret key is passed as a parameter
- **No logging or error messages**: the functions return outcomes; calling code handles display
- **No extra validation beyond the spec**: claim_id format is `EXP-\d+`, decision is "approve" or "reject", signature is 64 hex chars

## Implementation notes

Each function is self-contained:
- `sign()` uses `hmac.HMAC()` with SHA256, returns `.hexdigest()` 
- `make_token()` joins three parts with dots, calls `sign()` on that string, appends signature
- `check_token()` splits on dots, validates each part's format, reconstructs the payload, calls `sign()` to get expected signature, uses `hmac.compare_digest()` to compare, checks expiry
- `record_decision()` executes one UPDATE with WHERE clause guard, returns `cursor.rowcount == 1`

No imports beyond what's already in `links.py` (currently just `sqlite3`). We'll add `hmac` and `hashlib` at the top.
