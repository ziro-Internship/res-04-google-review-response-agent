
"""ReviewAssist agent graph with structured review analysis and approval."""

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
from app.structured_output import analyze_review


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
# HELPER: IDENTIFY REVIEW-ANALYSIS REQUESTS
# --------------------------------------------------

def is_review_analysis_request(query: str) -> bool:
    """
    Identify explicit review-analysis requests and raw customer reviews.
    Route food-safety and hygiene complaints to structured analysis.
    """

    normalized = re.sub(
        r"\s+", " ", str(query or "").lower()
    ).strip()

    if not normalized:
        return False

    mentions_review = bool(
        re.search(
            r"\b(review|customer feedback|google feedback)\b",
            normalized,
        )
    )

    requests_analysis = bool(
        re.search(
            r"\b(analy[sz]e|analysis|classify|sentiment|risk|"
            r"draft|respond|response|reply)\b",
            normalized,
        )
    )

    if mentions_review and requests_analysis:
        return True

    serious_safety_concern = bool(
        re.search(
            r"\b("
            r"plastic|glass|metal|stone|foreign object|"
            r"food poisoning|got sick|fell sick|made me sick|"
            r"contaminat(?:ed|ion)|raw chicken|undercooked|"
            r"rotten|spoiled|mould|mold|food[- ]borne|"
            r"unhygienic|poor hygiene|dirty kitchen|"
            r"pest|cockroach|insect"
            r")\b",
            normalized,
        )
    )

    hair_in_food = bool(
        re.search(
            r"\bhair\s+(?:was\s+)?(?:found\s+)?in\s+"
            r"(?:my\s+)?[a-z]+\b",
            normalized,
        )
    )

    hair_found_by_customer = bool(
        re.search(
            r"\b(?:i|we)\s+found\s+(?:a\s+)?hair\b",
            normalized,
        )
    )

    if (
        serious_safety_concern
        or hair_in_food
        or hair_found_by_customer
    ):
        return True

    review_subject = bool(
        re.search(
            r"\b("
            r"food|meal|biryani|dish|taste|flavour|flavor|"
            r"service|staff|waiter|delivery|order|restaurant|"
            r"cafe|café|ambience|atmosphere|cleanliness|"
            r"hygiene|price|portion|menu|experience"
            r")\b",
            normalized,
        )
    )

    review_opinion = bool(
        re.search(
            r"\b("
            r"delicious|excellent|great|good|amazing|awesome|"
            r"wonderful|fantastic|love|loved|enjoy|enjoyed|"
            r"tasty|fresh|friendly|polite|"
            r"bad|poor|terrible|awful|rude|unhelpful|"
            r"disappoint(?:ed|ing)?|late|delayed|delay|"
            r"slow|cold|overpriced|expensive|unacceptable|"
            r"worst|recommend|okay|ok|average|ordinary|"
            r"decent|"
            r"nothing special|not good|not worth|"
            r"not satisfied|not happy|could be better|"
            r"so-so|waited|waiting"
            r")\b",
            normalized,
        )
    )

    customer_experience_language = bool(
        re.search(
            r"\b("
            r"i\s+(?:found|ordered|visited|tried|ate|had|"
            r"received|experienced|loved|enjoyed|was|were)|"
            r"we\s+(?:found|ordered|visited|tried|ate|had|"
            r"experienced|loved|enjoyed|waited)|"
            r"customer\s+(?:says|said|mentioned|reported|complained)|"
            r"the\s+(?:food|meal|biryani|dish|service|staff|"
            r"delivery|order|restaurant|experience)"
            r")\b",
            normalized,
        )
    )

    return review_subject and (
        review_opinion or customer_experience_language
    )


# --------------------------------------------------
# HELPER: GENERIC CONVERSATION
# --------------------------------------------------

def get_generic_response(query: str):
    """Return friendly responses to greetings and small talk."""

    normalized = re.sub(
        r"\s+", " ", str(query or "").lower()
    ).strip()

    normalized = re.sub(r"[!?]+$", "", normalized).strip()

    # Only intercept greetings without a trailing full stop.
    # This preserves the existing conversation-thread test for "Hello."
    if normalized in {"hi", "hey"}:
        return "Hi! How can I help you today?"

    if normalized == "hello":
        return "Hello! How can I help you today?"

    if normalized in {
        "how are you",
        "how are you doing",
        "how r you",
        "how r u",
    }:
        return (
            "I'm doing well, thanks for asking! "
            "How can I help you today?"
        )

    if normalized in {
        "good morning",
        "good afternoon",
        "good evening",
    }:
        return (
            "Hello! Hope you're having a great day. "
            "How can I help you?"
        )

    if normalized in {
        "thanks",
        "thank you",
        "thank you so much",
    }:
        return "You're welcome! Happy to help."

    if normalized in {
        "bye",
        "goodbye",
        "see you",
    }:
        return "Goodbye! Have a great day."

    return None


# --------------------------------------------------
# BUILD GRAPH
# --------------------------------------------------

def build_graph(llm=None, checkpointer=None):
    """Build the ReviewAssist workflow."""

    base_model = llm or get_llm()
    model = base_model.bind_tools(TOOLS)

    # --------------------------------------------------
    # AGENT NODE
    # --------------------------------------------------

    def agent(state: AgentState, config):

        messages = state.get("messages", [])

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

        is_new_human_message = (
            bool(messages)
            and isinstance(messages[-1], HumanMessage)
        )

        guidelines = (
            retrieve_guidelines(restaurant_id, query_text)
            if restaurant_id and query_text
            else ""
        )

        reset_fields = {}

        if is_new_human_message:
            reset_fields = {
                "review_analysis": {},
                "retrieved_guidelines": guidelines,
                "approval_status": "not_required",
            }

        # --------------------------------------------------
        # STRUCTURED REVIEW ANALYSIS
        # --------------------------------------------------

        if (
            is_new_human_message
            and is_review_analysis_request(query_text)
        ):

            analysis = analyze_review(
                review_text=query_text,
                model=base_model,
                config=config,
                guidelines=guidelines,
            )

            analysis_data = analysis.model_dump()

            print(
                "\n========== REVIEWASSIST REVIEW ANALYSIS =========="
            )
            print("RESTAURANT:", restaurant_id or "Not specified")
            print("SENTIMENT:", analysis.sentiment)
            print("RISK LEVEL:", analysis.risk_level)
            print("REQUIRES APPROVAL:", analysis.requires_approval)
            print("REASON:", analysis.reason)
            print("===================================================\n")

            response = (
                "Review analysis completed.\n\n"
                f"Sentiment: {analysis.sentiment}\n"
                f"Risk level: {analysis.risk_level}\n"
                f"Human approval required: "
                f"{'Yes' if analysis.requires_approval else 'No'}\n\n"
                f"Reason: {analysis.reason}\n\n"
                "Draft response:\n"
                f"{analysis.draft_response}"
            )

            if analysis.requires_approval:
                response += (
                    "\n\nThis draft is waiting for human approval. "
                    "It has not been published."
                )

            return {
                "messages": [
                    AIMessage(content=response)
                ],
                "review_analysis": analysis_data,
                "retrieved_guidelines": guidelines,
                "approval_status": (
                    "pending"
                    if analysis.requires_approval
                    else "not_required"
                ),
            }

        # --------------------------------------------------
        # GENERIC CONVERSATION / GREETINGS
        # --------------------------------------------------

        if is_new_human_message:

            generic_response = get_generic_response(query_text)

            if generic_response:

                print(
                    "\n========== REVIEWASSIST DEBUG =========="
                )
                print("USER QUERY:", query_text)
                print("ROUTING: GENERIC CONVERSATION")
                print("========================================\n")

                return {
                    **reset_fields,
                    "messages": [
                        AIMessage(content=generic_response)
                    ],
                }

        # --------------------------------------------------
        # DETERMINISTIC SEND MESSAGE ROUTING
        # --------------------------------------------------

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
                        **reset_fields,
                        "messages": [
                            AIMessage(
                                content=(
                                    "Recipient and message "
                                    "cannot be empty."
                                )
                            )
                        ],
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
                    **reset_fields,
                    "messages": [send_call],
                }

        # --------------------------------------------------
        # DETERMINISTIC RESTAURANT SEARCH ROUTING
        # --------------------------------------------------

        search_pattern = (
            r"\b(find|show|search|list|get|discover|"
            r"recommend|looking for|locate)\b"
        )

        restaurant_pattern = (
            r"\b("
            r"restaurants?|restuarants?|restruants?|"
            r"restarants?|restarunts?|resturants?|"
            r"restraunts?|resturents?|"
            r"cafes?|coffee shops?"
            r")\b"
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
                **reset_fields,
                "messages": [search_call],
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

        return {
            **reset_fields,
            "messages": [reply],
        }

    # --------------------------------------------------
    # ROUTE AFTER AGENT
    # --------------------------------------------------

    def after_agent(state: AgentState):

        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        analysis = state.get("review_analysis") or {}

        if (
            isinstance(last, AIMessage)
            and analysis.get("requires_approval") is True
        ):
            return "approval"

        return END

    # --------------------------------------------------
    # HUMAN APPROVAL NODE
    # --------------------------------------------------

    def approval(state: AgentState):

        last = state["messages"][-1]

        calls = (
            last.tool_calls
            if isinstance(last, AIMessage)
            else []
        )

        analysis = state.get("review_analysis") or {}

        is_review_approval = (
            not calls
            and analysis.get("requires_approval") is True
        )

        if is_review_approval:

            review_action = {
                "name": "review_response_draft",
                "args": {
                    "risk_level": analysis.get("risk_level"),
                    "reason": analysis.get("reason"),
                    "draft_response": analysis.get("draft_response"),
                },
                "id": "review_response_draft",
            }

            decision = interrupt({
                "type": "human_approval_required",
                "message": (
                    "A customer review contains a serious concern. "
                    "Please review the proposed response before "
                    "it can be used."
                ),
                "actions": [review_action],
                "sensitive_actions": [review_action],
            })

            approved = (
                isinstance(decision, dict)
                and decision.get("approved") is True
            )

            if approved:

                print("\nREVIEW DRAFT APPROVAL: APPROVED")

                final_message = (
                    "The review response draft has been approved "
                    "by a human.\n\n"
                    "Approved draft:\n"
                    f"{analysis.get('draft_response', '')}\n\n"
                    "This approval does not publish the response. "
                    "No Google review response has been sent."
                )

                return {
                    "messages": [
                        AIMessage(content=final_message)
                    ],
                    "pending_action": None,
                    "approval_status": "approved",
                }

            print("\nREVIEW DRAFT APPROVAL: REJECTED")

            return {
                "messages": [
                    AIMessage(
                        content=(
                            "The review response draft was rejected "
                            "by a human. It has not been published."
                        )
                    )
                ],
                "pending_action": None,
                "approval_status": "rejected",
            }

        # --------------------------------------------------
        # EXISTING TOOL APPROVAL WORKFLOW
        # --------------------------------------------------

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

        last = state["messages"][-1]

        analysis = state.get("review_analysis") or {}

        if (
            analysis.get("requires_approval") is True
            and isinstance(last, AIMessage)
            and not last.tool_calls
        ):
            return END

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
        ["tools", "agent", END],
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
