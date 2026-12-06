"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from operator import add
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state: conversation, usage counts, steps and tool results."""
    contents: Annotated[list[types.Content], add]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: Annotated[list, add]
    tool_results: Annotated[list, add]
    last_tool_calls: list  # not accumulated; replaced each turn
    reply: str  # the model's last text answer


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
    # Get the tools once, outside the graph
    tools = await list_tools(session)
    
    async def model_step(state: State) -> State:
        """Call the model and update state with the reply, usage and step."""
        result = await call_model(state["contents"], tools)
        
        return {
            "contents": [result["content"]],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
            "steps": [ai_step(state["ai_calls"] + 1, result)],
            "last_tool_calls": result["tool_calls"],
            "reply": result["text"] or state.get("reply", ""),
        }
    
    async def tool_step(state: State) -> State:
        """Call each tool the model asked for, and update state with results and steps."""
        calls_and_results = []
        new_steps = []
        new_tool_results = []
        
        for call in state["last_tool_calls"]:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                new_steps.append(make_tool_step(call.name, result, time.time() - start))
                new_tool_results.append({"name": call.name, "data": result})
            except Exception as e:
                calls_and_results.append((call, e))
                new_steps.append(make_tool_step(call.name, e, time.time() - start))
        
        return {
            "contents": [tool_reply(calls_and_results)],
            "steps": new_steps,
            "tool_results": new_tool_results,
            "last_tool_calls": [],
        }
    
    def should_continue(state: State) -> str:
        """Route to tool_step if tools were requested and limit not reached; otherwise end."""
        if state["last_tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()
    
    # Run the graph
    initial_state = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "last_tool_calls": [],
        "reply": "",
    }
    
    final_state = await app.ainvoke(initial_state)
    
    return {
        "reply": final_state.get("reply", ""),
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
