# Requirements - Module 3b: The guard and the agent

## Goal
Add an AI agent to FinnacleDesk that uses a model-tool loop: the AI model decides which tool to call, the desk executes it, and the model answers from the results. Add a guard that refuses messages about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard function checks the message text for staff IDs (E followed by 3 digits, case-insensitive like E012 or e012). If the message contains any staff ID that is not the asker's own ID, the guard returns a refusal dict with "title" and "reason" keys, written in plain language for the employee. If the message contains no staff IDs, or only the asker's own ID, the guard returns None and the message proceeds.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" asked by E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" asked by E017 both return None.

### FR2: Refused messages make no AI call and no tool call
When the guard refuses a message, handler.py returns a refusal response immediately. The agent never runs, so no AI call and no tool call happen. The steps list contains only one entry: a refusal step.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count stays 0, and the response steps contain only `["refusal"]`.

### FR3: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with two nodes (model_step and tool_step) and routing. It starts the conversation with the user's message in Gemini's Content format. The model_step calls the model with the conversation and the available tools; the model either returns text (the answer) or asks for tools. If the model asks for tools and fewer than 4 AI calls have been made, the routing edge goes to tool_step, which calls each tool and appends the results to the conversation, then routes back to model_step. If the model returns text without requesting tools, or if 4 AI calls have been made, the routing edge goes to END.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that when the fake model requests tools once then answers, the agent makes 2 AI calls and calls the tool. `test_the_agent_stops_after_four_ai_calls` checks that even with a model that never stops requesting tools, the agent stops at 4 AI calls.

### FR4: Agent returns reply, steps, usage and tool results
The agent's return dict includes:
- `reply`: the model's final text (empty string if stopped at the 4-call limit without an answer)
- `steps`: the "What I did" entries in the order they happened (use `ai_step()` for each AI call and `tool_step()` for each tool call)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: a list of dicts with `{"name": tool_name, "data": tool_result}` for each tool called

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that steps come back as `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks that two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

## Guardrails

### GR1: No other employee's data reaches the model (enforced in code)
The guard runs before the agent. It checks the message text with a regex pattern `\b[Ee]\d{3}\b` (word-boundary, E or e, exactly 3 digits, word-boundary). If any match is not the asker's ID, the function returns a refusal and the agent never runs. This is enforced in code, not in a prompt, because code cannot be talked around.

**How tested:** Regex pattern matches E012, e012, but not E12 or the012. Guard logic compares each match (case-insensitively) to asker_id. If any match differs, refusal is returned. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model call count stays 0.

### GR2: Agent stops after 4 AI calls (enforced in code)
The agent tracks `ai_calls` in its state, incrementing it after each model_step. The routing edge checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS = 4). Once 4 AI calls have been made, the edge routes to END even if the model is still requesting tools. This hard limit prevents runaway loops and cost overruns, and is enforced in code, not in a prompt.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times. The test confirms `model.calls <= 4` and `result["ai_calls"] <= 4`.

## Non-functional Requirements

### NFR1: Use only given helper functions
The agent calls `list_tools(session)`, `call_model(contents, tools)`, `call_tool(session, name, arguments, asker_id)`, `tool_reply(calls_and_results)`, `ai_step(number, result)`, and `tool_step(name, result, seconds)` from model_tools.py. It does not call Gemini or MCP directly.

**How tested:** Code review and successful test execution confirm the agent uses the provided functions.

### NFR2: State changes only in nodes, not edges
LangGraph ignores state changes made in edge functions. All state modifications (incrementing ai_calls, appending to conversation, updating reply, appending steps, accumulating usage) happen inside model_step or tool_step. The edge function only returns the next node's name or END.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is populated (it would be empty if state were changed in an edge).

### NFR3: Use LangGraph 1.2.16 as pinned
The agent imports `langgraph` and uses `StateGraph`, matching the version pinned in pyproject.toml. No upgrade or downgrade.

**How tested:** `uv run check.py` and successful test execution confirm the correct version.
