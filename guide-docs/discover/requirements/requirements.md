# Requirements: decide_claim() in plain Python

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. The decision applies three rules in plain Python code—no AI call, no file access, no database query—so it cannot be fooled by text on a receipt that tries to give orders.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively. If the grade is empty or not in the rule card, the claim goes to manager review (not approved, not refused).

**Test:** A grade 3 employee claiming ₹2500 passes; ₹2501 goes to manager review. An empty grade goes to manager review.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days before today. We calculate `(today - expense_date).days` and pass if the result is 30 or less. A claim that is 31 days old is refused with `decided_by = "FIN-003"`.

**Test:** An expense dated 30 days ago passes; 31 days ago is refused by FIN-003.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor name and expense date. Vendor names are compared case-insensitively with normalized spaces: convert to uppercase, strip leading and trailing spaces, and collapse multiple internal spaces to one. We build a set of `(normalized_vendor, date)` tuples once from `earlier_claims`, so each lookup is O(1). A duplicate is refused with `decided_by = "FIN-008"`.

**Test:** "Cafe Aroma" on 2026-12-07 is a duplicate of "CAFE  AROMA " on the same date, but not of "Cafe Aroma" on 2026-12-02.

### FR4: Decision priority
The three rules run in order: meal limit, deadline, duplicate. If the claim fails multiple rules, the last failure wins. A duplicate that is also past the deadline reports `decided_by = "FIN-008"`. If all three rules pass, the claim is approved with `decided_by = "AUTO-001"`. If anything is unclear (over the limit, unknown grade, but not duplicate or late), the claim goes to `manager_review` with `decided_by = ""`.

**Test:** A duplicate claim that is 60 days old is refused by FIN-008, not FIN-003.

### FR5: Return structured checks
The function returns a dict with `decision`, `decided_by`, and `checks`. Each check is a dict with `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean). All three rule checks appear in the list, in order: FIN-001, FIN-003, FIN-008.

**Test:** The `checked` field is non-empty for every check and shows what values were compared (e.g., "₹2600 vs grade 3 limit ₹2500").

## Guardrails

**G1: Pure function**  
`decide_claim()` has no side effects and reads no external state. Everything it needs arrives as arguments. This makes it easy to test and impossible to fool with external input.  
*Enforced by:* The function signature accepts all inputs as arguments. No imports of file I/O, database, or AI libraries inside the function body.

**G2: Safe default to manager review**  
Anything not clearly fine goes to `manager_review`, never to `approved`. An unknown grade, an amount over the limit, or any other unexpected condition sends the claim to a person.  
*Enforced by:* The logic checks for a grade in the `meal_limit` dict; if not found, decision is `manager_review`. If amount exceeds the limit, decision is `manager_review`.

**G3: Dates as dates, not strings**  
Date comparisons use `datetime.date` arithmetic, not string sorting, to avoid errors like treating "2026-10-01" as older than "2026-9-30".  
*Enforced by:* Parse `expense_date` with `date.fromisoformat()` and calculate `(today - expense_date).days`.

**G4: Efficient duplicate detection**  
Build the duplicate set once, not inside a loop. Each duplicate check is a single set lookup, O(1), so the function scales with many earlier claims.  
*Enforced by:* Build a set of `(normalized_vendor, date)` tuples before checking the current claim. The duplicate check is `if (normalized, parsed_date) in earlier_set`.

## How requirements will be tested

- **Unit tests:** `tests/test_module4.py` has 11 locked tests covering all three rules, edge cases (exactly at limit, 30 vs 31 days), grade boundaries, decision priority, and the structure of the `checks` list.
- **Integration test:** File RC-14.png as employee E012, confirming it reaches "Approved automatically (AUTO-001)".
- **Code quality:** `uv run check.py` checks formatting, type hints, and docstrings.
- **Regression:** `uv run pytest` runs all tests, including earlier modules, to ensure nothing broke.
