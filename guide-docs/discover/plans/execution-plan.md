# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`** - Compute HMAC-SHA256 and return as 64 lowercase hex characters
   - Import `hmac` and `hashlib`
   - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`

2. **`make_token(claim_id, decision, expires_at, key)`** - Build the token
   - Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on that payload
   - Return `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** - Validate structure, signature and expiry
   - Split the token by dots and check it has exactly 4 parts
   - Extract claim_id, decision, expiry_str, provided_signature
   - Validate claim_id matches pattern `EXP-\d+` (using regex)
   - Validate decision is "approve" or "reject"
   - Validate expiry_str is all digits
   - Validate provided_signature is exactly 64 hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Compute the expected signature by calling `sign()` on the first three parts
   - Compare with `hmac.compare_digest(expected, provided_signature)`
   - If signatures don't match, return `("invalid", "", "")`
   - Parse expiry as int and check if `now >= expiry`
   - If expired, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE
   - Execute `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
   - Parameters: `(new_status, "manager", claim_id, "manager_review")`
   - Get the row count from the cursor
   - Return `True` if row count is 1, `False` if 0
   - Don't commit

## Tests to Write

No new tests needed. The module uses the locked test file `tests/test_module5.py`.

## Tests to Run

1. `uv run pytest tests/test_module5.py` - All 10 tests for the four functions
2. `uv run pytest` - All tests including earlier modules
3. `uv run approvals.py list` - Show waiting claims with links
4. `uv run approvals.py decide "<link>"` - Record a decision and verify second click is refused
5. `uv run check.py` - Code quality checks

## What This Plan Will Not Do

- Change any file other than `links.py`
- Modify the locked test file `tests/test_module5.py`
- Add logging or error messages (the functions return outcomes, not exceptions)
- Validate that the secret key is 32 bytes (the caller guarantees this)
- Check the database schema (approvals.py and earlier modules created it)

## Unit of Work

This is one unit: fill in four functions in `links.py` that work together as the signed link system. All four must be complete for any of them to be useful.
