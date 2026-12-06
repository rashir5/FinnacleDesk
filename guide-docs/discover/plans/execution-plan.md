# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function

**Why:** This is the only file that needs changes. The tool will be added after the existing `search_handbook` tool, following the same pattern.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` that accepts no fields (empty model for input validation)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` with:
  - Context parameter to access `ctx.request_context.meta.asker_id`
  - Comprehensive docstring describing what it returns for the AI model
  - Logic to read and filter `data/expense_claims.csv`
  - Sorting by `submitted_on` date, newest first
  - Return as JSON string (following the `search_handbook` pattern)

## Work Order

1. **Add the empty input model** - Define `GetMyExpenseClaimsInput` as an empty Pydantic BaseModel to enforce zero inputs

2. **Add the tool function** - Write `get_my_expense_claims()` with:
   - Check for asker_id from metadata, raise error if missing
   - Open and read the CSV file using Python's csv module
   - Filter rows where employee_id matches the asker
   - Sort by submitted_on date descending
   - Return as JSON array

3. **Test with locked tests** - Run `pytest tests/test_module3a.py` to verify all requirements

4. **Test with tools_check.py** - Verify E017 and E012 see only their own claims

5. **Run check.py** - Ensure code quality checks pass

## Tests to Write

No new tests needed. The module uses the locked test file `tests/test_module3a.py` which already contains all necessary tests.

## What We Will NOT Do

- ❌ No changes to `mcp_runtime.py` - it already handles passing asker_id in metadata
- ❌ No changes to `handler.py` - this tool isn't integrated with the agent yet (that's Module 3b)
- ❌ No changes to the data files - they are given and work as-is
- ❌ No changes to `tests/test_module3a.py` - it's locked
- ❌ No caching layer - each call reads the CSV fresh for simplicity
- ❌ No data validation - we trust the CSV structure and content
- ❌ No database - the CSV file is the data source for now
