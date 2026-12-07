# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

The manager decides claims by opening an Approve or Reject link and pressing Confirm. The link carries a cryptographic signature that prevents forgery or alteration, and the database enforces that only the first decision counts, even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: Generate a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is HMAC-SHA256 (64 lowercase hex characters) over the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", 1800172800, KEY)` and verify the token starts with "EXP-0035.approve.1800172800." followed by 64 hex characters. Verify that signing the same payload with a different key produces a different signature.

### FR2: Compute HMAC-SHA256 signature
`sign(payload, key)` returns the HMAC-SHA256 of the payload (as UTF-8 bytes) with the given key, as 64 lowercase hexadecimal characters.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"` (the expected value from the test). Verify that changing any character in the payload or the key changes the signature.

### FR3: Validate token structure and signature
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is:
- `"invalid"` if the token doesn't have exactly four dot-separated parts, the claim_id doesn't match pattern "EXP-" followed by digits, the decision isn't "approve" or "reject", the expiry isn't all digits, the signature isn't 64 hex characters, or the signature doesn't match (and return `"", ""` for claim_id and decision)
- `"expired"` if the signature is valid but `now >= expires_at`
- `"ok"` if the token is well-formed, the signature matches, and it hasn't expired

Signatures must be compared with `hmac.compare_digest()`, never `==`, to prevent timing attacks.

**Test:** A good token returns `("ok", claim_id, decision)`. Changing any character in the claim_id, decision, expiry or signature returns `("invalid", "", "")`. A token signed with a different key returns `("invalid", "", "")`. A token where `now >= expires_at` returns `("expired", claim_id, decision)`. Badly formed tokens (wrong number of parts, claim_id without "EXP-", non-numeric expiry, signature not 64 hex) return `("invalid", "", "")`.

### FR4: Record decision (first click wins)
`record_decision(conn, claim_id, new_status)` records the manager's decision by executing one UPDATE statement: `UPDATE claims SET status = new_status, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The function returns `True` if the row count is 1 (this click was first) or `False` if the row count is 0 (someone already decided). The function does not commit; the caller owns the transaction.

**Test:** On a claim with status `'manager_review'`, the first call returns `True` and the status changes to the new_status with decided_by = `'manager'`. A second call with a different new_status returns `False` and the status does not change. A call on a claim with any other status returns `False` and nothing changes.

## Guardrails

### G1: Links cannot be forged
A link is valid only if its signature matches the first three parts of the token. Changing any character in the claim_id, decision or expiry breaks the signature, and `check_token()` returns `"invalid"`. The secret key never leaves `approvals.py` and is never logged or printed.

**Code enforcement:** `check_token()` computes the HMAC-SHA256 of the payload and compares it to the provided signature using `hmac.compare_digest()` (constant-time comparison). If they don't match, the function returns `("invalid", "", "")`.

**Test:** The test `test_a_changed_letter_is_refused` modifies one character in each part of a valid token and verifies that all return `("invalid", "", "")`.

### G2: Only the first decision counts
If the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing. This is true even if both requests arrive at the database at the same moment (concurrent transactions).

**Code enforcement:** `record_decision()` uses one guarded UPDATE: `WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this click was first: 1 means first, 0 means already decided. No separate read-then-write, so two concurrent transactions cannot both see the same status and both update.

**Test:** The test `test_a_second_click_changes_nothing` calls `record_decision()` twice with different statuses and verifies that only the first one changes the database.

### G3: Expired links are refused
A token at or past its expiry time (now >= expires_at) is refused with outcome `"expired"`, even if the signature is valid.

**Code enforcement:** `check_token()` parses the expiry as an integer and compares `now >= expires_at`. If true, it returns `("expired", claim_id, decision)` without recording anything.

**Test:** The test `test_an_expired_link_is_refused` creates a token that expired in the past and one that expires at exactly `now`, and verifies both return `"expired"`.

## Success Criteria

The module is complete when:
1. All tests in `tests/test_module5.py` pass
2. All earlier tests still pass
3. `uv run approvals.py list` shows a waiting claim with working links
4. `uv run approvals.py decide "<link>"` records the decision once and refuses a second click
5. `uv run check.py` passes
