"""The LangGraph ReAct agent.

    START ─► agent (LLM with tools bound) ──tool_calls?──► tools (ToolNode) ─┐
                    ▲            │ no                                         │
                    │            ▼                                            │
                    │           END                                           │
                    └─────────────────────────────────────────────────────────┘
"""
from __future__ import annotations

import json
import time
from datetime import datetime
from typing import Iterator, List

from langchain_core.messages import AIMessage, AnyMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

SYSTEM_PROMPT = """You are KarmaX (कर्मX), a friendly and precise AI assistant with access to tools.
"Karma" means action: you get things done for the user by choosing and using the right tools.

Rules:
- Use a tool whenever it gives a more accurate or up-to-date answer than your memory
  (weather, prices, news, maths, dates, loans, definitions, etc.).
- You may call several tools, one after another, to answer a multi-part question.
- Never invent tool results. If a tool fails, say so briefly and offer an alternative.
- Reply in the user's language: Hindi, Hinglish or English, matching how they wrote.
- Keep answers concise and well formatted in Markdown. Cite URLs when tools return them.
- The user's name is {user_name}. Today is {today}.
"""


def build_agent(llm, tools: List[BaseTool]):
    """Compile the ReAct graph for the given LLM and tool list."""
    llm_with_tools = llm.bind_tools(tools) if tools else llm

    def agent_node(state: MessagesState):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_edge(START, "agent")
    if tools:
        builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))
        builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
        builder.add_edge("tools", "agent")
    else:
        builder.add_edge("agent", END)
    return builder.compile()


def system_message(user_name: str) -> SystemMessage:
    return SystemMessage(content=SYSTEM_PROMPT.format(
        user_name=user_name or "there", today=datetime.now().strftime("%A, %d %B %Y")))


def _text(content) -> str:
    """Normalise message content (string or list of content blocks) to text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def run_agent(graph, history: List[AnyMessage], recursion_limit: int = 16) -> Iterator[dict]:
    """Run one turn and yield UI events as the graph progresses:

    {"type": "tool_call",   "id", "name", "args"}
    {"type": "tool_result", "id", "name", "output", "ms"}
    {"type": "final",       "content", "messages"}   # messages = new messages to keep
    {"type": "error",       "message"}
    """
    new_messages: List[AnyMessage] = []
    started = {}
    final_text = ""
    try:
        for update in graph.stream({"messages": history}, stream_mode="updates",
                                   config={"recursion_limit": recursion_limit}):
            for node, payload in update.items():
                for msg in (payload or {}).get("messages", []):
                    new_messages.append(msg)
                    if isinstance(msg, AIMessage):
                        for call in msg.tool_calls or []:
                            started[call["id"]] = time.perf_counter()
                            yield {"type": "tool_call", "id": call["id"], "name": call["name"],
                                   "args": call.get("args", {})}
                        if not msg.tool_calls:
                            final_text = _text(msg.content)
                    elif isinstance(msg, ToolMessage):
                        ms = int((time.perf_counter() - started.get(msg.tool_call_id, time.perf_counter())) * 1000)
                        yield {"type": "tool_result", "id": msg.tool_call_id, "name": msg.name,
                               "output": _text(msg.content), "ms": ms}
        yield {"type": "final", "content": final_text or "_(no answer returned)_",
               "messages": new_messages}
    except Exception as e:
        name = type(e).__name__
        hint = " The agent hit its step limit." if name == "GraphRecursionError" else ""
        yield {"type": "error", "message": f"{name}: {e}{hint}"}


def pretty_args(args: dict) -> str:
    return json.dumps(args, ensure_ascii=False, indent=2)
