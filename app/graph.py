
"""ReviewAssist agent graph with deterministic routing and human approval."""

import json
import re
from pathlib import Path
from uuid import uuid4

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


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


# --------------------------------------------------
# HELPER: FORMAT RESTAURANT SEARCH RESULTS
# --------------------------------------------------

def format_search_results(content):
    """Convert restaurant search output into readable text."""

    if isinstance(content, str):
        try:
            content = json.loads(content)
        except (json.JSONDecodeError, TypeError):
            return content

    if isinstance(content, dict):
        content = [content]

    if not isinstance(content, list):
        return str(content)

    if not content:
        return "No restaurants found matching your search."

    results = []

    for index, restaurant in enumerate(content, start=1):

        if not isinstance(restaurant, dict):
            results.append(f"{index}. {restaurant}")
            continue

        name = restaurant.get("name", "Unknown restaurant")
        restaurant_id = restaurant.get("restaurant_id", "N/A")
        city = restaurant.get("city", "N/A")
        area = restaurant.get("area", "N/A")
        business_type = restaurant.get("business_type", "N/A")

        results.append(
            f"{index}. {name}\n"
            f"   Restaurant ID: {restaurant_id}\n"
            f"   Business Type: {business_type}\n"
            f"   City: {city}\n"
            f"   Area: {area}"
        )

    return (
        f"Found {len(content)} restaurant(s):\n\n"
        + "\n\n".join(results)
    )


# --------------------------------------------------
# BUILD GRAPH
# --------------------------------------------------

def build_graph(llm=None, checkpointer=None):
    """Build the ReviewAssist workflow."""

    model = (llm or get_llm()).bind_tools(TOOLS)

    # --------------------------------------------------
    # AGENT NODE
    # --------------------------------------------------

    def agent(state: AgentState):

        messages = state.get("messages", [])

        # Get the latest human query.
        query = next(
            (
                message.content
                for message in reversed(messages)
                if isinstance(message, HumanMessage)
            ),
            "",
        )

        query_text = str(query).strip()
        normalized_query = query_text.lower()

        restaurant_id = state.get("restaurant_id", "")

        # Retrieve restaurant-specific guidelines.
        guidelines = (
            retrieve_guidelines(restaurant_id, query_text)
            if restaurant_id and query_text
            else ""
        )

        # Only route a NEW human message.
        is_new_human_message = (
            bool(messages)
            and isinstance(messages[-1], HumanMessage)
        )

        # --------------------------------------------------
        # DETERMINISTIC SEND MESSAGE ROUTING
        # --------------------------------------------------

        # Only intercept the explicit format:
        # send Recipient Name: Your message
        #
        # Other requests beginning with "send", such as
        # appointment confirmations, go to the LLM.

        if is_new_human_message:

            send_match = re.fullmatch(
                r"send\s+([^:]{1,100})\s*:\s*(.{1,4000})",
                query_text,
                flags=re.IGNORECASE | re.DOTALL,
            )

            if send_match:

                recipient = send_match.group(1).strip()
                message_text = send_match.group(2).strip()

                if not recipient or not message_text:

                    return {
                        "messages": [
                            AIMessage(
                                content=(
                                    "Recipient and message "
                                    "cannot be empty."
                                )
                            )
                        ]
                    }

                send_call = AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "send_message",
                            "args": {
                                "to": recipient,
                                "text": message_text,
                            },
                            "id": str(uuid4()),
                            "type": "tool_call",
                        }
                    ],
                )

                print(
                    "\n========== REVIEWASSIST DEBUG =========="
                )
                print("USER QUERY:", query_text)
                print("ROUTING: FAST SEND MESSAGE")
                print("RECIPIENT:", recipient)
                print("MESSAGE:", message_text)
                print("========================================\n")

                return {
                    "messages": [send_call]
                }

        # --------------------------------------------------
        # DETERMINISTIC RESTAURANT SEARCH ROUTING
        # --------------------------------------------------

        search_pattern = (
            r"\b(find|show|search|list|get|discover|"
            r"recommend|looking for|locate)\b"
        )

        restaurant_pattern = (
            r"\b(restaurants?|restuarants?|restruants?|"
            r"cafes?|coffee shops?)\b"
        )

        is_restaurant_search = (
            is_new_human_message
            and bool(re.search(search_pattern, normalized_query))
            and bool(re.search(restaurant_pattern, normalized_query))
        )

        if is_restaurant_search:

            search_call = AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "search_restaurants",
                        "args": {"query": query_text},
                        "id": str(uuid4()),
                        "type": "tool_call",
                    }
                ],
            )

            print(
                "\n========== REVIEWASSIST DEBUG =========="
            )
            print("USER QUERY:", query_text)
            print("ROUTING: FAST RESTAURANT SEARCH")
            print("========================================\n")

            return {
                "messages": [search_call]
            }

        # --------------------------------------------------
        # NORMAL LLM PROCESSING
        # --------------------------------------------------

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

        print(
            "\n========== REVIEWASSIST DEBUG =========="
        )
        print("USER QUERY:", query_text)
        print("LLM TOOL CALLS:", reply.tool_calls)
        print("LLM RESPONSE:", reply.content)
        print("========================================\n")

        result = {
            "messages": [reply]
        }

        if state.get("approval_status"):
            result["approval_status"] = state["approval_status"]

        return result

    # --------------------------------------------------
    # ROUTE AFTER AGENT
    # --------------------------------------------------

    def after_agent(state: AgentState):

        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        return END

    # --------------------------------------------------
    # HUMAN APPROVAL NODE
    # --------------------------------------------------

    def approval(state: AgentState):

        calls = state["messages"][-1].tool_calls

        risky = [
            call
            for call in calls
            if call["name"] in NEEDS_APPROVAL
        ]

        # Safe tools do not require approval.
        if not risky:

            return {
                "pending_action": None,
                "approval_status": "not_required",
            }

        decision = interrupt({

            "type": "human_approval_required",

            "message": (
                "The agent wants to execute sensitive actions."
            ),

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

        # Approved actions.
        if approved:

            print("\nAPPROVAL STATUS: APPROVED")

            return {
                "pending_action": None,

                "approved_action_ids": [
                    call["id"]
                    for call in risky
                ],

                "approval_status": "approved",
            }

        # Rejected actions.
        print("\nAPPROVAL STATUS: REJECTED")

        rejected_messages = [
            ToolMessage(
                content=(
                    "Action cancelled: "
                    "human approval was rejected."
                ),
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

    # --------------------------------------------------
    # ROUTE AFTER APPROVAL
    # --------------------------------------------------

    def after_approval(state: AgentState):

        if state.get("approval_status") == "rejected":
            return "agent"

        return "tools"

    # --------------------------------------------------
    # ROUTE AFTER TOOL EXECUTION
    # --------------------------------------------------

    def after_tools(state: AgentState):
        """Send restaurant search results directly to formatter."""

        messages = state["messages"]

        last_tool_call = next(
            (
                message
                for message in reversed(messages)
                if isinstance(message, AIMessage)
                and message.tool_calls
            ),
            None,
        )

        if last_tool_call:

            tool_names = {
                call["name"]
                for call in last_tool_call.tool_calls
            }

            if tool_names == {"search_restaurants"}:

                print(
                    "\nROUTING: DIRECT SEARCH RESULT RESPONSE"
                )

                return "search_response"

        return "agent"

    # --------------------------------------------------
    # RESTAURANT SEARCH RESPONSE NODE
    # --------------------------------------------------

    def search_response(state: AgentState):

        messages = state["messages"]

        last_tool_call = next(
            (
                message
                for message in reversed(messages)
                if isinstance(message, AIMessage)
                and message.tool_calls
            ),
            None,
        )

        if not last_tool_call:

            return {
                "messages": [
                    AIMessage(
                        content="Unable to retrieve restaurant results."
                    )
                ]
            }

        search_call_ids = {
            call["id"]
            for call in last_tool_call.tool_calls
        }

        tool_results = [
            message
            for message in messages
            if isinstance(message, ToolMessage)
            and message.tool_call_id in search_call_ids
        ]

        if not tool_results:

            response = (
                "Restaurant search completed, "
                "but no results were returned."
            )

        else:

            response_parts = [
                format_search_results(message.content)
                for message in tool_results
            ]

            response = "\n\n".join(response_parts)

        print("\n========== SEARCH RESULTS ==========")
        print(response)
        print("====================================\n")

        return {
            "messages": [
                AIMessage(content=response)
            ],
            "approval_status": "not_required",
        }

    # --------------------------------------------------
    # CREATE LANGGRAPH
    # --------------------------------------------------

    graph = StateGraph(AgentState)

    graph.add_node("agent", agent)
    graph.add_node("approval", approval)
    graph.add_node("tools", ToolNode(TOOLS))
    graph.add_node("search_response", search_response)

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

    graph.add_conditional_edges(
        "tools",
        after_tools,
        ["agent", "search_response"],
    )

    graph.add_edge("search_response", END)

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )


# --------------------------------------------------
# TERMINAL EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    load_dotenv()

    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": "cli"
        }
    }

    print("\n======================================")
    print("       REVIEWASSIST AI AGENT")
    print("======================================")
    print("Type 'exit' to stop.")
    print("======================================")

    while True:

        try:

            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in {"exit", "quit"}:
                print("\nReviewAssist stopped.")
                break

            out = graph.invoke(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config,
            )

            # --------------------------------------------------
            # HANDLE HUMAN APPROVAL INTERRUPTS
            # --------------------------------------------------

            while True:

                snapshot = graph.get_state(config)

                if (
                    not snapshot.tasks
                    or not snapshot.tasks[0].interrupts
                ):
                    break

                request = (
                    snapshot.tasks[0].interrupts[0].value
                )

                print("\n======================================")
                print("       HUMAN APPROVAL REQUIRED")
                print("======================================")

                print(request["message"])

                for action in request["actions"]:

                    print(f"\nAction: {action['name']}")
                    print(f"Arguments: {action['args']}")

                choice = input(
                    "\nApprove the entire batch? (y/n): "
                ).strip().lower()

                approved = choice == "y"

                out = graph.invoke(
                    Command(
                        resume={
                            "approved": approved
                        }
                    ),
                    config,
                )

                if not approved:

                    print(
                        "\nAction rejected. "
                        "No tools in this batch were executed."
                    )

            # --------------------------------------------------
            # DISPLAY FINAL RESPONSE
            # --------------------------------------------------

            if out.get("approval_status") == "rejected":

                print(
                    "\nReviewAssist: "
                    "The requested actions were cancelled."
                )

            else:

                final_message = out["messages"][-1]

                print(
                    "\nReviewAssist:",
                    final_message.content
                )

        except KeyboardInterrupt:

            print("\n\nReviewAssist stopped.")
            break

        except Exception as error:

            print(
                f"\nReviewAssist Error: {error}"
            )

            print(
                "Check the terminal traceback "
                "if the problem continues."
            )
