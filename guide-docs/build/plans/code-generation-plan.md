# Code Generation Plan: Module 5

## Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py
- [x] Add `import re` at the top of links.py for the claim_id pattern check

### Step 2: Implement sign()
- [x] Remove the NotImplementedError
- [x] Encode the payload as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Compute HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hex digest: `.hexdigest()`

### Step 3: Implement make_token()
- [x] Remove the NotImplementedError
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

### Step 4: Implement check_token() - structure validation
- [x] Remove the NotImplementedError
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack the parts: `claim_id, decision, expiry_str, provided_signature = parts`
- [x] Validate claim_id matches `EXP-\d+` using `re.fullmatch(r"EXP-\d+", claim_id)`; if not, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is all digits using `.isdigit()`; if not, return `("invalid", "", "")`
- [x] Validate provided_signature is exactly 64 characters and all hex using `len() == 64` and `all(c in "0123456789abcdef" for c in provided_signature)`; if not, return `("invalid", "", "")`

### Step 5: Implement check_token() - signature verification
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `expected_signature = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If they don't match, return `("invalid", "", "")`

### Step 6: Implement check_token() - expiry check
- [x] Parse the expiry as an integer: `expires_at = int(expiry_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 7: Implement record_decision()
- [x] Remove the NotImplementedError
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Get the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise (use `return cursor.rowcount == 1`)

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify all checks pass
