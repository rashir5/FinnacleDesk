# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini AI model and receive answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Send Question to Gemini
The function creates a Gemini client using the API key from `.env`, sends the user's message text with the system instruction, and receives a response from the `gemini-3.5-flash-lite` model.

**Test:** Call `call_gemini("What is my meal limit?", "Be brief.")` and verify the returned dict contains a "reply" field with text.

### FR2: Return Accurate Token Counts
The function reads token counts from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them in a dict with keys `input_tokens`, `output_tokens`, `total_tokens`. Token counts are never estimated or invented.

**Test:** Verify the returned `usage_metadata` dict matches the response object's actual counts (the test reads 12, 5, 17 from the fake response).

### FR3: Retry on Failure
When a call fails with any exception, the function waits and tries again. It makes at most 3 attempts total, with exponentially increasing waits (1 to 4 seconds). After 3 failures, it raises `GeminiAPIError` with a short message. Each retry attempt is logged at WARNING level.

**Test:** Inject a `RuntimeError("503 The model is overloaded")` on the first attempt. Verify the function retries and succeeds on the second attempt. Inject 5 consecutive failures and verify exactly 3 attempts are made before `GeminiAPIError` is raised.

### FR4: Report Total Duration
The function measures elapsed time from start to finish, including all retry attempts and their wait delays, and returns it in seconds.

**Test:** Verify the returned `duration` is a number >= 0.

### FR5: Handle Empty Responses
If Gemini returns a response object with no text or an empty `text` field, the function returns an empty string `""` for the reply, not an error.

**Test:** This is covered implicitly by FR1's test structure (the function must handle whatever Gemini returns).

## Guardrails

### GR1: API Key Security
The API key is read from `os.getenv("GEMINI_API_KEY")` and never logged, printed, or written to any file. Only the Gemini client receives it.

**How enforced:** Code review before commit. The key check command finds no keys in staged files.

### GR2: No Code Changes Outside Scope
Only `gemini_client.py`'s `call_gemini()` function body changes. The `@traceable` decorator, imports, `MODEL_NAME`, and all other given files remain untouched.

**How enforced:** Execution plan lists only `gemini_client.py`. Code review confirms no other files modified.

### GR3: LangSmith Tracing Preserved
The existing `@traceable` decorator above `call_gemini()` stays intact so LangSmith receives token counts and calculates cost from the returned `usage_metadata` dict.

**How enforced:** Visual inspection that the decorator line is unchanged in the final code.

## Summary
This module makes FinnacleDesk reliable and cost-aware by implementing a production-ready AI call: accurate token tracking for every answer, automatic retries for transient failures, and secure key handling.
