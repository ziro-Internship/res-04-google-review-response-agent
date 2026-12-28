"""The agent's state: everything the graph remembers."""

from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    # Conversation history
    messages: Annotated[list[BaseMessage], add_messages]

    # Restaurant context for RAG
    restaurant_id: str

    # Day 15: Structured review analysis
    review_analysis: dict[str, Any]

    # Day 15: Retrieved restaurant-specific brand guidelines
    retrieved_guidelines: str

    # Action waiting for human approval
    pending_action: dict[str, Any] | None

    # Exact tool call IDs approved by the human
    approved_action_ids: list[str]

    # Current approval result
    approval_status: str