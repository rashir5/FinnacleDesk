# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Write the refusal_for() function:
  - Use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs
  - Convert asker_id to uppercase for case-insensitive comparison
  - Loop through each match, convert to uppercase, and compare to asker_id
  - If any match differs from asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims and information."}`
  - If no mismatches, return None

## Step 2: Import dependencies for agent.py
- [x] Add imports at the top of agent.py:
  - `from typing import TypedDict`
  - `from langgraph.graph import StateGraph, START, END`
  - `from google.genai import types`
  - `import time`
  - Import helper functions: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define the state TypedDict
- [x] Create `class AgentState(TypedDict):` with these fields:
  - `conversation: list[types.Content]` - Gemini conversation history
  - `asker_id: str` - who is asking
  - `session: ClientSession` - MCP session (passed through)
  - `tools: list[dict]` - available tools from MCP server
  - `reply: str` - final answer text
  - `steps: list[dict]` - "What I did" entries
  - `ai_calls: int` - count of AI calls made
  - `input_tokens: int` - accumulated input tokens
  - `output_tokens: int` - accumulated output tokens
  - `total_tokens: int` - accumulated total tokens
  - `tool_results: list[dict]` - tools called with their results

## Step 4: Implement model_step(state)
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `ai_calls` by 1
- [x] Accumulate `input_tokens`, `output_tokens`, `total_tokens` from result["usage_metadata"]
- [x] Append result["content"] to conversation
- [x] If result["text"] is not empty, set `reply` to result["text"]
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to steps (number is after increment)
- [x] Return dict with updated fields (LangGraph merges this into state)

## Step 5: Implement tool_step(state)
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from conversation (the model's response with tool calls)
- [x] Extract tool_calls from the last message's parts (look for function_call parts)
- [x] Create empty list `calls_and_results`
- [x] Create empty list `new_tool_results` for tracking
- [x] For each tool call:
  - Record start time
  - Try to call `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Catch exceptions and store them as the result
  - Calculate seconds elapsed
  - Append (call, result_or_exception) to calls_and_results
  - Append `tool_step(call.name, result_or_exception, seconds)` to steps
  - Append `{"name": call.name, "data": result}` to new_tool_results (only if not exception)
- [x] Append `tool_reply(calls_and_results)` to conversation
- [x] Extend tool_results with new_tool_results
- [x] Return dict with updated fields

## Step 6: Implement should_continue(state)
- [x] Define function `should_continue(state: AgentState) -> str`
- [x] Get the last conversation entry (index -1)
- [x] Check if any part has a function_call attribute
- [x] If tool calls exist AND `state["ai_calls"] < MAX_AI_CALLS`, return "tools"
- [x] Otherwise return END

## Step 7: Implement answer(session, text, asker_id)
- [x] Define async function `answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Call `await list_tools(session)` to get available tools
- [x] Create initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Create initial state dict with:
  - conversation: [user_message]
  - asker_id: asker_id
  - session: session
  - tools: tools_list
  - reply: ""
  - steps: []
  - ai_calls: 0
  - input_tokens, output_tokens, total_tokens: 0
  - tool_results: []
- [x] Create StateGraph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Add edges:
  - `graph.add_edge(START, "model")`
  - `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with:
  - reply: final_state["reply"]
  - steps: final_state["steps"]
  - ai_calls: final_state["ai_calls"]
  - input_tokens, output_tokens, total_tokens: from final_state
  - tool_results: final_state["tool_results"]

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3b.py -v` to verify all tests pass
- [x] Run the success criteria checks from the module prompt
- [x] Run `uv run check.py` to verify project-wide validation

## Step 9: Fix any issues
- [x] If tests fail, debug and fix
- [x] Re-run tests until all pass
