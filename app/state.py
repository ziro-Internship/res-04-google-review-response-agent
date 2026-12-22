"""The agent's state: everything the graph remembers while it works (Day 9)."""
from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    # Chat history
    messages: Annotated[list[BaseMessage], add_messages]

    # Action waiting for human approval
    pending_action: dict[str, Any] | None

    # Human approval status
    approved: bool