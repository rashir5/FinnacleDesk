# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of the `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only code that needs to be written. The function currently raises `NotImplementedError`. We'll replace that with:
- Create a Gemini client using the API key from environment variables
- Define an internal function that calls `client.models.generate_content()` with the model name, message, and system instruction
- Wrap that internal function with tenacity's retry decorator (3 attempts max, exponential backoff)
- Measure total elapsed time from start to finish
- Extract the response text and token counts from the response object
- Return a dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, raise `GeminiAPIError` with a brief message
- Log each retry attempt at WARNING level

**Lines affected:** Only the function body (lines after the docstring, replacing the `raise NotImplementedError` line).

## Tests to Run

### 1. Unit Tests
Run `uv run pytest tests/test_module1.py` to verify:
- The function returns Gemini's answer
- Token counts come from the response's usage_metadata
- The question and system instruction are sent correctly
- Duration is measured
- Failed calls are retried
- Exactly 3 attempts are made before giving up

### 2. Integration Test via CLI
Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify:
- A real Gemini call works end-to-end
- The response includes a reply
- Token counts are real numbers above zero

### 3. Full System Check
Run `uv run check.py` to verify:
- All endpoints work
- Handler processes messages correctly
- Gemini API responds
- LangSmith tracing is configured

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain exactly as they are.
- **No new dependencies:** All required libraries (`google-genai`, `tenacity`, `langsmith`, `python-dotenv`) are already in `pyproject.toml`.
- **No validation of the API key:** If the key is missing or invalid, the Gemini client will raise its own error. We don't add separate validation.
- **No conversation history handling:** Module 1 sends only the current message. History handling comes in Module 3.
- **No image support:** The handler already rejects images. `call_gemini()` only handles text.
- **No custom error types for different failure modes:** All failures after 3 retries become `GeminiAPIError`.

## Work Units

This is one small unit of work: filling one function body in one file. The implementation will take 15-20 lines of code.
