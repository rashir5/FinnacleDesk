"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date from ISO string to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate detection set
    # Normalize vendor: strip, uppercase, collapse multiple spaces to one
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.split()).upper()
    
    earlier_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Step 3: Check FIN-001 meal limit
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        limit_passed = amount <= limit
        limit_checked = f"₹{amount:,.2f} vs grade {grade} limit ₹{limit:,.2f}"
    else:
        limit_passed = False
        limit_checked = f"grade '{grade}' not found in meal limits"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": limit_checked,
        "passed": limit_passed
    }
    
    # Step 4: Check FIN-003 deadline
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    deadline_passed = age_days <= max_age_days
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Expense within 30 days",
        "checked": f"{age_days} days old vs {max_age_days} day limit",
        "passed": deadline_passed
    }
    
    # Step 5: Check FIN-008 duplicate
    normalized_vendor = normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{normalized_vendor}' on {claim['expense_date']}",
        "passed": not is_duplicate
    }
    
    # Step 6: Determine decision and decided_by based on priority
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not limit_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [check_fin001, check_fin003, check_fin008]
    }
