
"""The agent graph (Days 5, 9-10).

    START -> agent -> (tool call?) -> approval -> tools -> agent -> ... -> END

- agent: reads chat history and retrieves restaurant guidelines using RAG.
- approval: risky tools stop until approved.
- tools: executes requested tools.
- MemorySaver: remembers conversations using thread_id.
"""

from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS
from app.rag.retriever import retrieve_guidelines


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    """Build and compile the ReviewAssist LangGraph workflow."""

    model = (llm or get_llm()).bind_tools(TOOLS)

    # Agent node: conversation + restaurant-specific RAG
    def agent(state: AgentState):
        messages = state.get("messages", [])

        # Find the latest user message for document retrieval.
        query = next(
            (
                message.content
                for message in reversed(messages)
                if message.type == "human"
            ),
            "",
        )

        # Retrieve guidelines only for the selected restaurant.
        restaurant_id = state.get("restaurant_id", "")

        guidelines = (
            retrieve_guidelines(restaurant_id, str(query))
            if restaurant_id
            else ""
        )

        # Add retrieved guidelines to the system prompt.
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

        return {"messages": [reply]}

    # Decide whether the agent requested a tool.
    def after_agent(state: AgentState):
        last = state["messages"][-1]

        return (
            "approval"
            if isinstance(last, AIMessage) and last.tool_calls
            else END
        )

    # Check whether a requested tool needs human approval.
    def approval(state: AgentState):
        calls = state["messages"][-1].tool_calls

        risky = [
            call
            for call in calls
            if call["name"] in NEEDS_APPROVAL
        ]

        if risky and not state.get("approved"):
            return {"pending_action": risky[0]}

        return {
            "pending_action": None,
            "approved": False,
        }

    # Route based on approval status.
    def after_approval(state: AgentState):
        return (
            END
            if state.get("pending_action")
            else "tools"
        )

    # Build graph.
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
        ["tools", END],
    )

    graph.add_edge("tools", "agent")

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )


# Run the agent directly from the terminal.
if __name__ == "__main__":
    from dotenv import load_dotenv
    from langchain_core.messages import HumanMessage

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

        if out.get("pending_action"):
            print(
                f"\nNeeds your approval: {out['pending_action']}"
            )

            if input("Approve? (y/n): ").strip().lower() == "y":
                graph.update_state(
                    config,
                    {"approved": True},
                    as_node="agent",
                )

                out = graph.invoke(None, config)

            else:
                graph.update_state(
                    config,
                    {"pending_action": None},
                )

                print("Okay, cancelled.")
                continue

        print("\nReviewAssist:", out["messages"][-1].content)
