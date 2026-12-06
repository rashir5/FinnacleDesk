# Requirement verification questions for Module 4

## Question 1: Date comparison boundary
When checking if an expense is at most 30 days old, which date arithmetic should we use?
- **A. `(today - expense_date).days <= 30` (Recommended)**
- B. `(today - expense_date).days < 30`
- C. Use calendar month boundaries instead of day count
- D. Other (please describe)

**Why A:** The docstring says "30 days passes, 31 fails", and the test confirms `expense_date="2026-11-09"` with `TODAY = date(2026, 12, 9)` should pass, which is exactly 30 days.

[Answer]: A

---

## Question 2: Order of refusal when multiple rules fail
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which rule should `decided_by` report?
- **A. FIN-008 (duplicate check comes last, wins) (Recommended)**
- B. FIN-003 (deadline check comes earlier)
- C. Report both rules separated by comma
- D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this: "a duplicate wins over the deadline" and expects `decided_by == "FIN-008"`.

[Answer]: A

---

## Question 3: Vendor normalization for duplicate detection
How should we normalize vendor names for comparison?
- **A. Convert to uppercase and collapse multiple spaces to single space, strip leading/trailing (Recommended)**
- B. Convert to lowercase and remove all spaces
- C. Keep original case but normalize spaces
- D. Other (please describe)

**Why A:** The test shows `"CAFE AROMA"` should match `"Cafe  Aroma "`. Converting to uppercase and normalizing spaces (strip + collapse internal spaces) handles both case and spacing differences.

[Answer]: A

---

## Question 4: Meal limit check when grade has no limit
When an employee's grade is not in the meal_limit dictionary (empty string or unknown grade), what should happen?
- **A. Go to manager_review (Recommended)**
- B. Refuse the claim
- C. Approve if under the lowest grade's limit
- D. Other (please describe)

**Why A:** The docstring says "anything not clearly fine goes to a person, never to approval" and "for example... no limit known for the grade". The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]: A

---

## Question 5: What to include in each check's "checked" field
The test `test_each_check_says_what_was_compared` requires that each check's "checked" field is non-empty. What level of detail?
- **A. Brief description: what value vs what threshold (e.g., "₹2600 vs grade 3 limit ₹2500") (Recommended)**
- B. Just the rule name restated
- C. Detailed formula and calculation
- D. Other (please describe)

**Why A:** The test only checks that `check["checked"]` is truthy (non-empty string). Brief, human-readable comparisons match the style in `claim_decision.py`'s AUTO-001 checks and help with debugging.

[Answer]: A

---

## Assumptions

1. **Date strings are well-formed:** The `expense_date` string in the claim will always be in `YYYY-MM-DD` format and can be parsed with `date.fromisoformat()`.

2. **Amount is numeric:** The `amount` field will always be a number (int or float), not a string.

3. **Earlier claims structure:** Each item in `earlier_claims` has at least `vendor` and `expense_date` keys.

4. **Rules structure is fixed:** The `rules` dict will always have `meal_limit` (a dict keyed by grade) and `max_age_days` (an int).

5. **Single currency:** All amounts are in rupees (INR); no currency conversion needed.

6. **No timezone complexity:** All dates are business dates without time-of-day or timezone concerns.
