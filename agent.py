"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]  # Gemini conversation history
    asker_id: str  # who is asking
    session: ClientSession  # MCP session (passed through, not modified)
    tools: list[dict]  # available tools from MCP server
    reply: str  # final answer text
    steps: list[dict]  # "What I did" entries
    ai_calls: int  # count of AI calls made
    input_tokens: int  # accumulated input tokens
    output_tokens: int  # accumulated output tokens
    total_tokens: int  # accumulated total tokens
    tool_results: list[dict]  # tools called with their results


async def model_step(state: AgentState) -> dict:
    """Call the model with the current conversation and tools.
    
    The model either returns text (the answer) or asks for tools.
    State changes: increments ai_calls, accumulates tokens, appends to conversation,
    updates reply if text is returned, appends ai_step.
    """
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    new_ai_calls = state["ai_calls"] + 1
    
    # Accumulate token usage
    usage = result["usage_metadata"]
    new_input = state["input_tokens"] + usage["input_tokens"]
    new_output = state["output_tokens"] + usage["output_tokens"]
    new_total = state["total_tokens"] + usage["total_tokens"]
    
    # Update conversation with model's response
    new_conversation = state["conversation"] + [result["content"]]
    
    # Update reply if model returned text
    new_reply = result["text"] if result["text"] else state["reply"]
    
    # Add this AI call to steps
    new_steps = state["steps"] + [ai_step(new_ai_calls, result)]
    
    return {
        "conversation": new_conversation,
        "ai_calls": new_ai_calls,
        "input_tokens": new_input,
        "output_tokens": new_output,
        "total_tokens": new_total,
        "reply": new_reply,
        "steps": new_steps,
    }


async def tool_step(state: AgentState) -> dict:
    """Call each tool the model requested and add results to conversation.
    
    State changes: appends tool results to conversation, extends tool_results list,
    appends tool_step entries for each tool call.
    """
    # Get the last message (the model's response with tool calls)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message parts
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    new_tool_results = []
    new_steps = list(state["steps"])
    
    # Execute each tool call
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            new_tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            # Pass the error to the model so it can handle it
            calls_and_results.append((call, e))
            result = e
        
        seconds = round(time.time() - start, 2)
        new_steps.append(make_tool_step(call.name, result, seconds))
    
    # Add tool results to conversation
    new_conversation = state["conversation"] + [tool_reply(calls_and_results)]
    
    # Merge new tool results with existing ones
    all_tool_results = state["tool_results"] + new_tool_results
    
    return {
        "conversation": new_conversation,
        "tool_results": all_tool_results,
        "steps": new_steps,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to continue calling tools or end.
    
    Returns "tools" if the model requested tools and we haven't hit the limit.
    Returns END otherwise. This is an edge function, so it doesn't change state.
    """
    # Check if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Create initial user message
    user_message = types.Content(role="user", parts=[types.Part(text=text)])
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [user_message],
        "asker_id": asker_id,
        "session": session,
        "tools": tools,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
