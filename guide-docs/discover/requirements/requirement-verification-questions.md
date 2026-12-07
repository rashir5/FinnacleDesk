# Requirement Verification Questions: Module 5

## Question 1: Token structure validation
When `check_token()` receives a token with the wrong number of parts (for example "EXP-0035.approve" with no expiry or signature), what should it return?

A. Return ("invalid", "", "") immediately  
B. Try to parse it anyway and return invalid only if the signature fails  
C. Raise an exception  
D. Return ("expired", "", "")  
E. Other (please describe)

**Recommended: A** - The docstring says "wrong form" means invalid, and the test `test_a_badly_formed_token_is_refused` expects ("invalid", "", "") for tokens with the wrong structure.

[Answer]: A

---

## Question 2: Claim ID format validation
Should `check_token()` check that the claim_id matches the pattern "EXP-" followed by digits (like EXP-0035)?

A. Yes, check the pattern and return invalid if it doesn't match  
B. No, accept any claim_id as long as the token has four parts and a valid signature  
C. Only check the prefix "EXP-"  
D. Other (please describe)

**Recommended: A** - The docstring says "claim IDs look like EXP-0035" is part of checking the form, and the test shows claim IDs follow this exact pattern.

[Answer]: A
---

## Question 3: Decision value validation
Should `check_token()` check that the decision is exactly "approve" or "reject"?

A. Yes, return invalid if it's anything else  
B. No, accept any decision value  
C. Accept "approve", "reject", "approved", and "rejected"  
D. Other (please describe)

**Recommended: A** - The docstring says "the decision is approve or reject" is part of the form check, and the test `test_a_changed_letter_is_refused` changes "approve" to "reject" and expects the original signature to fail.

[Answer]: A

---

## Question 4: Expiry time boundary
When the current time equals the expiry time exactly (now == expires_at), should the token be considered expired?

A. Yes, expired means now >= expires_at  
B. No, expired means now > expires_at  
C. Other (please describe)

**Recommended: A** - The test `test_an_expired_link_is_refused` checks both `NOW - 1` (clearly expired) and `NOW` itself, expecting both to return "expired".

[Answer]: A

---

## Question 5: Database transaction behavior
If `record_decision()` is called on a claim that is waiting, but the database connection is closed before the caller commits, what should happen?

A. Nothing changes in the database (the caller owns the transaction)  
B. record_decision should commit before returning  
C. record_decision should raise an exception  
D. Other (please describe)

**Recommended: A** - The rules say "record_decision() doesn't commit; approvals.py runs it inside its own transaction", and approvals.py manages BEGIN, COMMIT and ROLLBACK itself.

[Answer]: A

---

## Question 6: Signature comparison timing
Why must signatures be compared with `hmac.compare_digest()` instead of `==`?

A. It prevents timing attacks: `==` stops at the first different byte, revealing how much of a forged signature matched  
B. It's faster than `==`  
C. It converts the signature to a different format  
D. Other (please describe)

**Recommended: A** - The rules say "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right". This is a security requirement.

[Answer]: A

---

## Assumptions

1. The secret key in `data/approval.key` is always exactly 32 bytes, as shown in the test (`KEY = b"k" * 32`).

2. The expiry time in the token is always a Unix timestamp (seconds since 1970, UTC) as an integer written in decimal.

3. The signature is always lowercase hexadecimal (64 characters, from `hashlib.hexdigest()`).

4. `record_decision()` can trust that its caller (approvals.py) has already validated the token and checked that the new_status is either "approved" or "rejected".

5. The WHERE clause in `record_decision()` checks both the claim_id and status = 'manager_review', so if two threads try to record different decisions at the same moment, only one UPDATE will match and change a row.
