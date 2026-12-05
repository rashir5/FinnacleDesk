# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing and retry mechanism
- [x] Record the start time using `time.time()` to measure total duration
- [x] Define an internal helper function `_make_call()` that performs the actual Gemini API call
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] Add logging to `_make_call()` to log retry attempts at WARNING level using the existing logger

**Why:** We need to measure the full duration including retries, so timing wraps around the retry logic. The retry decorator handles the exponential backoff automatically. Tenacity's `reraise=True` ensures the final exception reaches our exception handler.

### Step 2: Create Gemini client and make the call
- [x] Inside `_make_call()`, create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object from `_make_call()`

**Why:** This follows the exact call pattern from the module prompt. The client is created fresh for each call attempt (tenacity will call `_make_call()` up to 3 times if needed).

### Step 3: Extract response data
- [x] Inside a try-except block in the main function body, call `response = _make_call()`
- [x] Extract the reply text: `reply = getattr(response, "text", "")` (safe extraction with empty string fallback)
- [x] Extract usage metadata from response: `usage = response.usage_metadata`
- [x] Build the usage dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`

**Why:** `getattr(response, "text", "")` handles the case where text is missing (FR5). The token counts must come from the actual response object, never invented.

### Step 4: Handle errors and return result
- [x] In the except clause, catch all exceptions with `except Exception as e:`
- [x] Log the final error at ERROR level
- [x] Raise `GeminiAPIError(f"Failed after 3 attempts: {str(e)}")`
- [x] In the success path, calculate duration: `duration = time.time() - start_time`
- [x] Return the dict: `{"reply": reply, "usage_metadata": {tokens}, "duration": duration}`

**Why:** All exceptions are caught and converted to `GeminiAPIError` after retries are exhausted. Duration is measured from start to the moment we have a result.

### Step 5: Verify implementation
- [x] Read the completed code and verify the `@traceable` decorator line above the function is unchanged
- [x] Verify no print statements or logging of the API key
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify real token counts appear
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These checks confirm the implementation meets all requirements before presenting to the student.
