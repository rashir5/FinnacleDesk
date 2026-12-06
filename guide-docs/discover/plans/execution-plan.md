# Execution Plan - Module 3b

## Files to Change

### 1. guard.py
**Current state:** Contains `refusal_for()` stub that raises NotImplementedError.

**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text, asker_id)`:
  - Use regex pattern `\b[Ee]\d{3}\b` to find all staff IDs in the text
  - Compare each match (case-insensitively) to asker_id
  - If any match is not the asker's ID, return `{"title": "...", "reason": "..."}`
  - Otherwise return None

**Why this order:** The guard must work first so we can test that refused messages never reach the agent.

### 2. agent.py
**Current state:** Contains `answer()` stub that raises NotImplementedError.

**Changes:**
- Import `TypedDict` from typing for state definition
- Import `StateGraph`, `START`, `END` from langgraph.graph
- Import the helper functions from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state TypedDict with these fields:
  - `conversation`: list of Content objects
  - `asker_id`: str
  - `session`: ClientSession (passed through, not modified)
  - `tools`: list of tool dicts
  - `reply`: str (the final answer)
  - `steps`: list of step dicts
  - `ai_calls`: int (count of AI calls)
  - `input_tokens`, `output_tokens`, `total_tokens`: int (accumulated usage)
  - `tool_results`: list of dicts with name and data
- Implement `model_step(state)`:
  - Call `call_model(state["conversation"], state["tools"])`
  - Increment `ai_calls`
  - Accumulate tokens
  - Append the returned content to conversation
  - If the model returned text, store it in `reply`
  - Append an ai_step to steps
  - Return the updated state fields
- Implement `tool_step(state)`:
  - For each tool call in the last model response, call the tool and record the result
  - Accumulate tool_results for the return value
  - Append tool_reply to conversation
  - Append a tool_step for each tool call
  - Return the updated state fields
- Implement `should_continue(state)`:
  - Get the last conversation entry (the model's response)
  - Check if it has function_call parts and if ai_calls < MAX_AI_CALLS
  - Return "tools" if both true, else END
- Implement `answer(session, text, asker_id)`:
  - Get tools from `list_tools(session)`
  - Create initial state with the user's message as the first Content
  - Build the StateGraph with model_step and tool_step nodes
  - Add edges: START -> model_step, model_step -> (conditional via should_continue), tools -> model_step
  - Compile and invoke the graph
  - Extract the final state and return the required dict

**Why this order:** The agent depends on the guard being done so we can test the full flow.

## Tests to Write

No new test files. All tests are in the locked `tests/test_module3b.py`. We will run:
- `uv run pytest tests/test_module3b.py` for all unit tests
- `uv run ask.py` commands for the success criteria checks
- `uv run check.py` for the project-wide validation

## What We Will Not Do

As stated in the module rules, we will NOT build:
- Conversation memory (keeping history across messages)
- Questions back to the user (asking for clarification)
- YAML allow-list (allowing specific cross-employee queries)

These features are in the full production build that the facilitator demonstrates, but are not part of this module's scope.

## Implementation Order

1. **Guard first:** Implement and test `guard.refusal_for()` so refused messages work correctly
2. **Agent second:** Implement the full LangGraph agent with state, nodes, and edges
3. **Integration test:** Run all tests including the chat page route test
4. **Validation:** Run the success criteria checks and check.py
