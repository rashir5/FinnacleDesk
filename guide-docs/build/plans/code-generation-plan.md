# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add the import for the csv module at the top of `finnacle_mcp_server/server.py` (after the existing imports)

- [x] **Step 2:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` as an empty class (no fields) to enforce zero inputs

- [x] **Step 3:** Write the `get_my_expense_claims()` function with the `@mcp.tool()` decorator, including:
  - Context parameter to access metadata
  - Comprehensive docstring for the AI model describing:
    - What the tool returns (JSON array of expense claims)
    - That it returns only the authenticated employee's claims
    - Each field and its format (dates YYYY-MM-DD, amounts in rupees)
    - That it takes no input
    - That claims are sorted newest first by submission date

- [x] **Step 4:** Inside the function, extract asker_id from `ctx.request_context.meta` using `getattr()` with None as default

- [x] **Step 5:** Check if asker_id is None and raise ValueError with the message "This tool requires authentication. No asker_id provided."

- [x] **Step 6:** Log the tool call to stderr using `logger.info()` with the asker_id

- [x] **Step 7:** Open and read `data/expense_claims.csv` using Python's csv.DictReader

- [x] **Step 8:** Filter the rows to keep only those where employee_id matches the asker_id

- [x] **Step 9:** Sort the filtered claims by submitted_on date in descending order (newest first)

- [x] **Step 10:** Return the claims as a JSON string using `json.dumps()` with `ensure_ascii=False` (following the search_handbook pattern)

- [x] **Step 11:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 12:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [x] **Step 13:** Run `uv run tools_check.py --as E012` and verify it shows only E012's claims (EXP-0031, EXP-0027)

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass
