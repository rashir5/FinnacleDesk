# Requirements Verification Questions - Module 1

## Question 1: Retry Strategy Scope
When a Gemini call fails, should we retry **all** exceptions (including network errors, timeouts, rate limits) or only specific error types?

**Options:**
A. Retry all exceptions (RuntimeError, network errors, timeouts, etc.)  
B. Retry only specific Gemini API errors (503, 429, rate limit errors)  
C. Retry only exceptions that contain certain keywords like "overload" or "unavailable"  
D. Other (please describe)

**Recommended:** A - The tests show `RuntimeError("503 The model is overloaded")` being retried, and real network issues (timeouts, DNS failures) should also retry. Retrying all exceptions is simpler and safer for a service desk that must answer reliably.

[Answer]:A

---

## Question 2: Duration Measurement
The function must return how long the call took, including retries. Should this duration include:

**Options:**
A. Only the successful API call time  
B. All retry attempts plus waits between them (total elapsed time)  
C. Only API call time, excluding wait delays  
D. Other (please describe)

**Recommended:** B - "including any retries" in the docstring means the student should see the full cost of a flaky connection. We measure from function start to finish.

[Answer]: B

---

## Question 3: Empty Response Handling
If Gemini returns a response object but the `text` field is empty or missing, what should we do?

**Options:**
A. Return an empty string "" for the reply field  
B. Raise GeminiAPIError because we got no answer  
C. Retry the call (count as a failure)  
D. Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, and an empty answer isn't necessarily a failure. The handler can decide how to present it to the user.

[Answer]: A

---

## Question 4: Logging Failed Attempts
When a retry happens, should we log a warning or info message so the student sees that the desk is trying again?

**Options:**
A. Log each failure at WARNING level before retrying  
B. Log each failure at INFO level  
C. Only log the final GeminiAPIError after all retries fail  
D. Other (please describe)

**Recommended:** A - Logging at WARNING helps the student understand what "retry" means in practice. They'll see the desk trying again without being alarmed, since the desk handles it gracefully.

[Answer]: A

---

## Assumptions

1. **API Key Source:** The key comes from `os.getenv("GEMINI_API_KEY")` as shown in the prompt's rules. If the key is missing or empty, the Gemini client itself will raise an error (we don't validate it separately).

2. **Response Structure:** The Gemini response object has `.text` for the answer and `.usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes. This matches the test file's `SimpleNamespace` structure.

3. **Model Name:** We use the given `MODEL_NAME = "gemini-3.5-flash-lite"` constant. We don't modify it or validate it.

4. **Tenacity Configuration:** The retry decorator goes on the internal call logic, not on the entire function. This is because we measure total duration ourselves, wrapping the retries.

5. **Thread Safety:** Not required for Module 1. The desk handles one message at a time in this version.
