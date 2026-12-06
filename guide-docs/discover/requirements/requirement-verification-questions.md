# Requirements Verification Questions - Module 3b

## Questions

### 1. Staff ID pattern matching
When checking for other employees' staff IDs in the guard, should we:

**A.** Match only the exact pattern E followed by 3 digits (E012, e012) ✓ **Recommended**  
**B.** Also match E followed by 2 or 4 digits  
**C.** Match any E followed by any number of digits  
**D.** Other (please describe)

**Why A:** The task examples show E012 and e012 specifically (3 digits), and employees.csv shows all IDs follow this pattern. This keeps the guard simple and predictable.

[Answer]: A

---

### 2. Multiple staff IDs in one message
If a message mentions multiple staff IDs, some belonging to the asker and some not (like "Compare my claims E017 with E012's claims"), should we:

**A.** Refuse if ANY staff ID in the message is not the asker's ✓ **Recommended**  
**B.** Allow if the asker's ID is mentioned anywhere  
**C.** Refuse only if ALL mentioned IDs are not the asker's  
**D.** Other (please describe)

**Why A:** The guardrail says "a question about another employee's claims is refused", and mixing IDs suggests accessing other employees' data. This is the safest approach.

[Answer]: A

---

### 3. Agent state structure
The LangGraph state should track which of these:

**A.** Conversation (Content list), asker_id, tools, reply, steps, usage totals, tool_results, ai_calls ✓ **Recommended**  
**B.** Only conversation, reply, and steps  
**C.** Everything in A plus session object  
**D.** Other (please describe)

**Why A:** We need the conversation for Gemini's format, tracking for the 4-call limit, the final reply and steps for the return value, and usage/tool_results for aggregation.

[Answer]: A

---

### 4. When to stop the agent loop
The agent should stop when:

**A.** The model returns text without tool calls, OR 4 AI calls have been made ✓ **Recommended**  
**B.** Only when the model returns text (no limit)  
**C.** Only after exactly 4 AI calls  
**D.** Other (please describe)

**Why A:** This matches the requirements: allow the model to answer naturally, but enforce a hard limit to prevent runaway loops and costs.

[Answer]: A

---

### 5. Handling tool errors
If a tool call fails (raises an exception), should the agent:

**A.** Pass the error to the model as a tool result, let it try again or answer ✓ **Recommended**  
**B.** Stop immediately and return an error message  
**C.** Skip that tool and continue without telling the model  
**D.** Other (please describe)

**Why A:** The model might be able to work around the error, try a different tool, or explain the limitation. This matches how `tool_reply()` already handles errors.

[Answer]: A

---

### 6. Edge routing logic
The routing edge after the model step should:

**A.** Go to tools if tool_calls exist AND ai_calls < MAX_AI_CALLS, else END ✓ **Recommended**  
**B.** Always go to tools if tool_calls exist (ignore limit)  
**C.** Check only the ai_calls limit  
**D.** Other (please describe)

**Why A:** We must respect both conditions: if the model wants tools AND we haven't hit the limit yet. After 4 calls, we stop even if the model is still requesting tools.

[Answer]: A

---

## Assumptions

1. **Case-insensitivity:** Staff IDs in messages can be uppercase (E012) or lowercase (e012), and we'll check for both.

2. **Exact format:** Staff IDs are exactly the letter E (or e) followed by exactly 3 digits, matching the pattern in employees.csv.

3. **No partial matches:** We won't flag text like "the012" or "E12" as staff IDs; we look for word boundaries.

4. **Tool execution:** Each tool call in a turn counts toward timing but not toward the 4-call AI limit (only AI calls count).

5. **Empty replies:** If we stop at 4 AI calls and the model never gave text, we return an empty reply string, letting handler.py show the fallback message.

6. **State immutability in edges:** All state changes happen in node functions (model_step, tool_step), never in edge functions, because LangGraph only applies state changes from nodes.

7. **Session handling:** The MCP session is passed into agent.answer() already open and will be closed by mcp_runtime after we return; we don't manage its lifecycle.

8. **TypedDict vs class:** LangGraph 1.2.16 works with both TypedDict state definitions and plain dicts; we'll use TypedDict for clarity.
