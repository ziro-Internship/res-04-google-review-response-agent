
"""ReviewAssist agent graph with Day 11 human approval guardrails."""

from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import interrupt, Command

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS
from app.rag.retriever import retrieve_guidelines


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    """Build the ReviewAssist workflow with human approval."""

    model = (llm or get_llm()).bind_tools(TOOLS)

    # Agent: conversation + restaurant-specific RAG
    def agent(state: AgentState):
        messages = state.get("messages", [])

        query = next(
            (
                message.content
                for message in reversed(messages)
                if message.type == "human"
            ),
            "",
        )

        restaurant_id = state.get("restaurant_id", "")

        guidelines = (
            retrieve_guidelines(restaurant_id, str(query))
            if restaurant_id
            else ""
        )

        context_prompt = SYSTEM_PROMPT

        if guidelines:
            context_prompt += (
                "\n\nRETRIEVED RESTAURANT BRAND GUIDELINES:\n"
                + guidelines
                + "\nFollow these guidelines when preparing responses."
            )

        reply = model.invoke(
            [
                SystemMessage(content=context_prompt),
                *messages,
            ]
        )

        result = {"messages": [reply]}

        # Preserve the human approval decision in the final graph state.
        if state.get("approval_status"):
            result["approval_status"] = state["approval_status"]

        return result

    # Check whether the agent requested tools.
    def after_agent(state: AgentState):
        last = state["messages"][-1]

        return (
            "approval"
            if isinstance(last, AIMessage) and last.tool_calls
            else END
        )

    # Pause execution when sensitive tools are requested.
    def approval(state: AgentState):
        calls = state["messages"][-1].tool_calls

        risky = [
            call
            for call in calls
            if call["name"] in NEEDS_APPROVAL
        ]

        if not risky:
            return {
                "pending_action": None,
                "approval_status": "not_required",
            }

        # Show the complete batch so the human knows
        # exactly what will execute after approval.
        decision = interrupt({
            "type": "human_approval_required",
            "message": "The agent wants to execute sensitive actions.",
            "actions": [
                {
                    "name": call["name"],
                    "args": call["args"],
                    "id": call["id"],
                }
                for call in calls
            ],
            "sensitive_actions": [
                {
                    "name": call["name"],
                    "args": call["args"],
                    "id": call["id"],
                }
                for call in risky
            ],
        })

        approved = (
            isinstance(decision, dict)
            and decision.get("approved") is True
        )

        if approved:
            return {
                "pending_action": None,
                "approved_action_ids": [
                    call["id"] for call in risky
                ],
                "approval_status": "approved",
            }

        # Rejection: prevent every tool in this batch
        # from being executed and return cancellation results.
        rejected_messages = [
            ToolMessage(
                content="Action cancelled: human approval was rejected.",
                tool_call_id=call["id"],
            )
            for call in calls
        ]

        return {
            "messages": rejected_messages,
            "pending_action": None,
            "approved_action_ids": [],
            "approval_status": "rejected",
        }

    # Route after the human decision.
    def after_approval(state: AgentState):
        if state.get("approval_status") == "rejected":
            return "agent"

        return "tools"

    graph = StateGraph(AgentState)

    graph.add_node("agent", agent)
    graph.add_node("approval", approval)
    graph.add_node("tools", ToolNode(TOOLS))

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        after_agent,
        ["approval", END],
    )

    graph.add_conditional_edges(
        "approval",
        after_approval,
        ["tools", "agent"],
    )

    graph.add_edge("tools", "agent")

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )


# Run the agent directly from the terminal.
if __name__ == "__main__":
    load_dotenv()

    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": "cli"
        }
    }

    print("ReviewAssist is running. Type Ctrl+C to stop.")

    while True:
        user_input = input("\n> ")

        out = graph.invoke(
            {"messages": [HumanMessage(content=user_input)]},
            config,
        )

        # Handle human approval interrupts.
        while True:
            snapshot = graph.get_state(config)

            if not snapshot.tasks or not snapshot.tasks[0].interrupts:
                break

            request = snapshot.tasks[0].interrupts[0].value

            print("\nHUMAN APPROVAL REQUIRED")
            print(request["message"])

            for action in request["actions"]:
                print(f"\nAction: {action['name']}")
                print(f"Arguments: {action['args']}")

            choice = input(
                "\nApprove the entire batch? (y/n): "
            ).strip().lower()

            approved = choice == "y"

            out = graph.invoke(
                Command(resume={"approved": approved}),
                config,
            )

            if not approved:
                print(
                    "\nAction rejected. "
                    "No tools in this batch were executed."
                )

        if out.get("approval_status") == "rejected":
            print(
                "\nReviewAssist: "
                "The requested actions were cancelled."
            )
        else:
            print(
                "\nReviewAssist:",
                out["messages"][-1].content,
            )
