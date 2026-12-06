# Requirements Verification Questions - Module 3a

## Question 1: Return format for empty results
When an employee has no expense claims (or an unknown employee ID is used), should the tool return an empty JSON array `[]`, or should it return an error message?

**Options:**
A. Return an empty JSON array `[]` (consistent with "no results found")
B. Return an error message stating no claims found
C. Return `null`
D. Other (please describe)

**Recommended:** A - An empty array is cleaner for the AI model to handle and aligns with typical API patterns. The test expects this behavior.

[Answer]: A

---

## Question 2: Sorting of claims
The requirement says "newest first". Should this be sorted by:

**Options:**
A. `expense_date` (the date the expense occurred)
B. `submitted_on` (the date the claim was submitted to the system)
C. Either one works, choose whichever makes more sense
D. Other (please describe)

**Recommended:** B - `submitted_on` represents when the claim entered the system, which is more relevant for an employee checking recent claims. The test data for E012 has expense_date 2026-11-20 and 2026-12-02, with submitted_on 2026-11-21 and 2026-12-02 respectively, expecting EXP-0031 before EXP-0027.

[Answer]: B

---

## Question 3: Error message when asker_id is missing
When the tool is called without an asker_id in the request meta, what error message should be shown?

**Options:**
A. "Missing asker_id in request metadata"
B. "This tool requires authentication. No asker_id provided."
C. "Cannot retrieve expense claims: asker not identified"
D. Other (please describe)

**Recommended:** B - Clear and security-focused, explaining why the call failed.

[Answer]: B

---

## Question 4: Date format in output
The rules specify dates should be in YYYY-MM-DD format. Should we:

**Options:**
A. Return dates exactly as they appear in the CSV (assume they're already YYYY-MM-DD)
B. Parse and reformat dates to ensure YYYY-MM-DD format
C. Return dates as ISO 8601 timestamps (with time component)
D. Other (please describe)

**Recommended:** A - The CSV already has dates in YYYY-MM-DD format, and the test expects exactly "2026-12-07". No need to parse and risk changing the format.

[Answer]: A

---

## Question 5: Handling CSV read errors
If the expense_claims.csv file is missing or cannot be read, should the tool:

**Options:**
A. Raise an error that propagates to the caller
B. Return an empty array and log the error
C. Return an error message in the tool result
D. Other (please describe)

**Recommended:** A - This is a system failure, not a "no results" case. The tool should fail loudly so the problem gets fixed.

[Answer]: A

---

## Question 6: Field inclusion in results
Should the tool return ALL fields from the CSV, or only specific fields?

**Options:**
A. Return all fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
B. Return only fields relevant to the employee (exclude internal fields like decided_by)
C. Return a minimal subset (claim_id, expense_date, amount, status)
D. Other (please describe)

**Recommended:** A - The test checks for all 8 fields listed (including decided_by), so return everything. The model can choose what to present to the user.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I am making these assumptions unless you tell me otherwise:

1. **CSV structure is stable**: The expense_claims.csv file has the exact columns shown in the data file and won't have variations in field names or order.

2. **Employee IDs are case-sensitive**: An employee_id of "e012" would not match "E012".

3. **No data validation needed**: The CSV data is trusted (amounts are valid numbers, dates are valid, etc.). The tool doesn't need to validate or clean the data.

4. **UTF-8 encoding**: The CSV file uses UTF-8 encoding with standard comma delimiters.

5. **Single-threaded access**: Since each MCP session is fresh and short-lived, we don't need to worry about concurrent access or file locking for the CSV.

6. **No caching**: Each tool call reads the CSV fresh from disk. This keeps the implementation simple and the data always current.

Please confirm these assumptions or let me know if any need adjustment.
