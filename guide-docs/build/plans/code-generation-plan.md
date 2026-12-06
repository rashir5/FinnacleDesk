# Code Generation Plan: decide_claim() in claim_rules.py

## Steps

- [x] **Step 1:** Parse the expense_date string to a `date` object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 2:** Build the duplicate detection set. For each claim in `earlier_claims`, normalize its vendor name (strip, convert to uppercase, collapse multiple spaces to one using `" ".join(vendor.split())`), then add the tuple `(normalized_vendor, claim["expense_date"])` to a set.

- [x] **Step 3:** Check FIN-001 meal limit. Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade is not in the dict, record the check as failed. If the grade is found, compare `claim["amount"]` to the limit: pass if at or under, fail if over. Build the check dict with `rule_id="FIN-001"`, `name="Meal limit for grade"`, `checked` describing the amount vs the limit (or "grade not found" if applicable), and `passed` as the boolean result.

- [x] **Step 4:** Check FIN-003 deadline. Calculate the age in days as `(today - expense_date).days`. Pass if `age <= rules["max_age_days"]`, fail if over. Build the check dict with `rule_id="FIN-003"`, `name="Expense within 30 days"`, `checked` describing the age and threshold, and `passed` as the boolean result.

- [x] **Step 5:** Check FIN-008 duplicate. Normalize the current claim's vendor the same way as in Step 2. Check if `(normalized_vendor, claim["expense_date"])` is in the earlier set. Pass if not found (not a duplicate), fail if found. Build the check dict with `rule_id="FIN-008"`, `name="Not a duplicate"`, `checked` describing the vendor and date looked up, and `passed` as the boolean result.

- [x] **Step 6:** Determine the decision and decided_by. If the duplicate check failed, set `decision="refused"` and `decided_by="FIN-008"`. Else if the deadline check failed, set `decision="refused"` and `decided_by="FIN-003"`. Else if the meal limit check failed (over limit or no limit for grade), set `decision="manager_review"` and `decided_by=""`. Else (all three passed), set `decision="approved"` and `decided_by="AUTO-001"`.

- [x] **Step 7:** Return the dict `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}` with the three checks in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 9:** Run `uv run pytest` to ensure all earlier module tests still pass.

- [x] **Step 10:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012`, and confirm the output contains "Approved automatically (AUTO-001)".

- [x] **Step 11:** Run `uv run check.py` and verify every line passes.
