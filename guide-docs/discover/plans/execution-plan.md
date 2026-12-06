# Execution Plan: Module 4

## Files to change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the three-rule logic:
1. Parse the expense date from the ISO string to a `date` object.
2. Build a set of normalized (vendor, date) tuples from `earlier_claims` for O(1) duplicate lookup.
3. Check FIN-001 meal limit: look up the grade in `rules["meal_limit"]`; if not found or amount exceeds limit, note the failure.
4. Check FIN-003 deadline: calculate `(today - expense_date).days` and compare to `rules["max_age_days"]`.
5. Check FIN-008 duplicate: normalize the claim's vendor name and check if `(normalized_vendor, expense_date)` is in the earlier set.
6. Build the three check dicts with `rule_id`, `name`, `checked`, and `passed`.
7. Determine `decision` and `decided_by` based on which checks failed, following the priority: duplicate > deadline > meal limit, with "manager_review" for meal limit failures and "approved" only if all pass.
8. Return the result dict.

## Tests to run

1. **Module 4 unit tests:** `uv run pytest tests/test_module4.py` — all 11 tests must pass.
2. **All tests:** `uv run pytest` — ensure earlier modules still work.
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — should print "Approved automatically (AUTO-001)".
4. **Code quality:** `uv run check.py` — formatting, type hints, docstrings.

## What we will not do

- We will not change the locked test file `tests/test_module4.py`.
- We will not modify any of the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`.
- We will not add new dependencies or libraries; the standard library's `datetime.date` is sufficient.
- We will not add UI changes or new API routes; this module focuses only on the decision logic.
- We will not add logging, caching, or performance optimization beyond the required set-based duplicate check.
