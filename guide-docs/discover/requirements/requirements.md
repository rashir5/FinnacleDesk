# Requirements: Get My Expense Claims Tool

## Goal

Add a secure tool to the FinnacleDesk MCP server that allows an employee to retrieve their own expense claims. The tool reads who is asking from the system (not from the AI model's input) and returns only that employee's claims, sorted newest first.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` must be added to `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the same pattern as the existing `search_handbook` tool.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes, confirming the tool appears in the MCP server's tool list.

### FR2: Zero-Input Interface
The tool accepts no parameters at all. This prevents the AI model from specifying an employee ID, ensuring the tool can only access the authenticated user's data.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming the tool's input schema has no properties.

### FR3: Identity from System
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta object is set by `mcp_runtime.py` and is never controlled by the AI model.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming that a call with no asker_id returns an error result with "asker" mentioned in the message.

### FR4: Data Filtering
The tool reads `data/expense_claims.csv` and returns only rows where `employee_id` matches the asker's ID. Employee IDs are case-sensitive (E012 ≠ e012).

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes for E017 (who has claim EXP-0033), and `test_claims_come_newest_first` confirms E012 sees only their two claims (EXP-0031, EXP-0027).

### FR5: Sorting
Claims are returned sorted by `submitted_on` date, newest first (descending order).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, expecting E012's claims in order [EXP-0031, EXP-0027], which have submitted_on dates 2026-12-02 and 2026-11-21.

### FR6: Complete Field Set
Each claim in the result includes all 8 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain in YYYY-MM-DD format as they appear in the CSV.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, checking all 8 fields are present and `expense_date` is exactly "2026-12-07".

### FR7: Empty Results
If the asker has no claims (or the employee ID is unknown), the tool returns an empty JSON array `[]`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes for employee E999.

### FR8: Tool Description
The tool's docstring describes what it returns for the AI model: a JSON array of the authenticated employee's expense claims, sorted newest first, with each field and its format documented (dates as YYYY-MM-DD, amounts in rupees), and explicitly states it takes no input.

**Test:** Manual review of the docstring against the pattern in `search_handbook`.

## Guardrails

### G1: Cross-Employee Access Prevention
The tool **must never** return claims belonging to a different employee than the authenticated asker. The employee ID comes only from `ctx.request_context.meta.asker_id`, which the runtime sets from the system, never from user input or model arguments.

**How enforced:** The tool accepts zero parameters (checked by Pydantic model with no fields). The CSV filtering uses only the asker_id from metadata. If asker_id is missing, the tool raises an error immediately.

**Test:** All test cases in `test_module3a.py` verify this: E017 sees only EXP-0033, E012 sees only their two claims, and no test allows specifying a different employee ID in arguments.

### G2: Authentication Required
If `ctx.request_context.meta.asker_id` is `None` or missing, the tool must raise a clear error rather than returning all claims or an empty result. The error message is "This tool requires authentication. No asker_id provided."

**How enforced:** The tool checks `asker_id` immediately using `getattr()` with a default of `None`, and raises `ValueError` if it's missing before any CSV access.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` confirms the tool returns an error result with "asker" in the message.

### G3: No Output Pollution
The tool logs only to standard error (using Python's logging module), never to standard output. MCP protocol runs over stdout, so any print() would break the connection.

**How enforced:** Use `logger.info()` or `logger.error()` for all logging. No `print()` statements in the tool code.

**Test:** `uv run tools_check.py --as E017` and `--as E012` both succeed, proving the MCP protocol remains intact.

### G4: File Access Errors Fail Loudly
If `data/expense_claims.csv` is missing or cannot be read, the tool raises an exception that propagates to the caller. This is a system failure, not a "no results" case.

**How enforced:** No try-except around the CSV file open. Let Python's built-in FileNotFoundError propagate naturally.

**Test:** Manual test with the CSV temporarily renamed would cause a tool error (not tested in automated tests since the file must exist for other tests).

## Success Criteria Summary

The module is complete when:

1. ✓ All tests in `tests/test_module3a.py` pass
2. ✓ `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims
3. ✓ `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027)
4. ✓ `uv run check.py` passes all checks
