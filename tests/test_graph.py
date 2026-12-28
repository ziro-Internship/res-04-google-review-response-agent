
"""Tests for ReviewAssist graph and approval workflows."""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from app.graph import build_graph
from app.llm import OfflineLLM
from app.tools.payments import PAYMENTS


def run(graph, thread, text, restaurant_id=None):
    """Run the graph with a unique thread ID."""
    config = {"configurable": {"thread_id": thread}}

    state = {"messages": [HumanMessage(content=text)]}

    if restaurant_id:
        state["restaurant_id"] = restaurant_id

    return graph.invoke(state, config)


class FakeToolLLM:
    """Fake LLM that requests a specific tool for graph testing."""

    def __init__(self, tool_name, tool_args):
        self.tool_name = tool_name
        self.tool_args = tool_args

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Tool result: {last.content}"
            )

        return AIMessage(
            content="",
            tool_calls=[
                {
                    "name": self.tool_name,
                    "args": self.tool_args,
                    "id": "day11_test_call",
                }
            ],
        )


def test_lookup_runs_end_to_end():
    graph = build_graph(OfflineLLM())

    out = run(graph, "t1", "find Hyderabad")

    assert "Here is what I found" in out["messages"][-1].content
    assert not out.get("__interrupt__")


def test_risky_tool_waits_for_approval():
    graph = build_graph(OfflineLLM())
    config = {"configurable": {"thread_id": "t2"}}

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(content="send Ravi: your order is ready")
            ]
        },
        config,
    )

    assert "__interrupt__" in out

    approval_request = out["__interrupt__"][0].value

    assert approval_request["type"] == "human_approval_required"
    assert approval_request["sensitive_actions"][0]["name"] == "send_message"

    out = graph.invoke(
        Command(resume={"approved": True}),
        config,
    )

    assert "(demo) message to Ravi" in out["messages"][-1].content
    assert out.get("approval_status") == "approved"


def test_risky_tool_rejection():
    graph = build_graph(OfflineLLM())
    config = {"configurable": {"thread_id": "t3"}}

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(content="send Ravi: your order is ready")
            ]
        },
        config,
    )

    assert "__interrupt__" in out

    out = graph.invoke(
        Command(resume={"approved": False}),
        config,
    )

    assert out.get("approval_status") == "rejected"

    assert not any(
        "(demo) message to Ravi" in str(message.content)
        for message in out["messages"]
    )


def test_plain_question_gets_an_answer():
    graph = build_graph(OfflineLLM())

    out = run(graph, "t4", "hello")

    assert out["messages"][-1].content


def test_payment_waits_for_human_approval():
    appointment_id = "APT_DAY11_APPROVAL_TEST"
    PAYMENTS.pop(appointment_id, None)

    llm = FakeToolLLM(
        "record_payment",
        {
            "customer_name": "Sumanth",
            "appointment_id": appointment_id,
            "amount": 500,
        },
    )

    graph = build_graph(llm)
    config = {
        "configurable": {
            "thread_id": "payment_approval_test"
        }
    }

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Record a payment of 500")
            ]
        },
        config,
    )

    assert "__interrupt__" in out
    assert appointment_id not in PAYMENTS

    approval_request = out["__interrupt__"][0].value

    assert any(
        action["name"] == "record_payment"
        for action in approval_request["sensitive_actions"]
    )

    out = graph.invoke(
        Command(resume={"approved": True}),
        config,
    )

    assert out.get("approval_status") == "approved"
    assert appointment_id in PAYMENTS
    assert PAYMENTS[appointment_id]["amount"] == 500


def test_payment_does_not_execute_after_rejection():
    appointment_id = "APT_DAY11_REJECT_TEST"
    PAYMENTS.pop(appointment_id, None)

    llm = FakeToolLLM(
        "record_payment",
        {
            "customer_name": "Sumanth",
            "appointment_id": appointment_id,
            "amount": 750,
        },
    )

    graph = build_graph(llm)
    config = {
        "configurable": {
            "thread_id": "payment_rejection_test"
        }
    }

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Record a payment of 750")
            ]
        },
        config,
    )

    assert "__interrupt__" in out
    assert appointment_id not in PAYMENTS

    out = graph.invoke(
        Command(resume={"approved": False}),
        config,
    )

    assert out.get("approval_status") == "rejected"
    assert appointment_id not in PAYMENTS


def test_appointment_confirmation_requires_approval():
    llm = FakeToolLLM(
        "send_appointment_confirmation",
        {
            "customer_name": "Ravi",
            "appointment_date": "2026-12-25",
            "appointment_time": "10:00 AM",
            "restaurant_name": "Deccan Spice House",
        },
    )

    graph = build_graph(llm)
    config = {
        "configurable": {
            "thread_id": "confirmation_approval_test"
        }
    }

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="Send an appointment confirmation to Ravi"
                )
            ]
        },
        config,
    )

    assert "__interrupt__" in out

    approval_request = out["__interrupt__"][0].value

    assert any(
        action["name"] == "send_appointment_confirmation"
        for action in approval_request["sensitive_actions"]
    )


def test_send_message_interrupt_has_evaluator_contract():
    graph = build_graph(OfflineLLM())

    out = run(
        graph,
        "t_send_message_contract",
        "send Ravi: your payment is due",
    )

    assert "__interrupt__" in out

    interrupt = out["__interrupt__"][0].value

    assert interrupt["type"] == "human_approval_required"

    assert any(
        action["name"] == "send_message"
        and action["args"]["to"] == "Ravi"
        and action["args"]["text"] == "your payment is due"
        for action in interrupt["sensitive_actions"]
    )


# --------------------------------------------------
# DAY 15: STRUCTURED REVIEW ANALYSIS TESTS
# --------------------------------------------------


def test_food_safety_review_requires_critical_approval():
    graph = build_graph(OfflineLLM())

    out = run(
        graph,
        "day15_critical_review",
        (
            "A customer left this review for Deccan Spice House: "
            "I found a piece of plastic in my biryani. "
            "Please analyze this review and draft a response."
        ),
        restaurant_id="REST001",
    )

    assert "__interrupt__" in out

    approval_request = out["__interrupt__"][0].value

    assert approval_request["type"] == "human_approval_required"

    action = approval_request["sensitive_actions"][0]

    assert action["name"] == "review_response_draft"
    assert action["args"]["risk_level"] == "critical"
    assert action["args"]["draft_response"]


def test_food_safety_review_can_be_approved():
    graph = build_graph(OfflineLLM())
    config = {
        "configurable": {
            "thread_id": "day15_review_approved"
        }
    }

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "A customer left this review for Deccan Spice House: "
                        "I found plastic in my biryani. "
                        "Please analyze this review and draft a response."
                    )
                )
            ],
            "restaurant_id": "REST001",
        },
        config,
    )

    assert "__interrupt__" in out

    out = graph.invoke(
        Command(resume={"approved": True}),
        config,
    )

    assert out["approval_status"] == "approved"
    assert out["pending_action"] is None

    final_response = out["messages"][-1].content

    assert "approved by a human" in final_response.lower()
    assert "Approved draft:" in final_response
    assert "does not publish" in final_response
    assert "No Google review response has been sent" in final_response


def test_food_safety_review_can_be_rejected():
    graph = build_graph(OfflineLLM())
    config = {
        "configurable": {
            "thread_id": "day15_review_rejected"
        }
    }

    out = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content=(
                        "A customer left this review for Deccan Spice House: "
                        "I found plastic in my biryani. "
                        "Please analyze this review and draft a response."
                    )
                )
            ],
            "restaurant_id": "REST001",
        },
        config,
    )

    assert "__interrupt__" in out

    out = graph.invoke(
        Command(resume={"approved": False}),
        config,
    )

    assert out["approval_status"] == "rejected"
    assert out["pending_action"] is None

    final_response = out["messages"][-1].content

    assert "rejected by a human" in final_response.lower()
    assert "not been published" in final_response.lower()


def test_review_analysis_does_not_interrupt_for_normal_feedback():
    graph = build_graph(OfflineLLM())

    out = run(
        graph,
        "day15_normal_review",
        (
            "A customer left this review: "
            "The food was delicious and the service was excellent. "
            "Please analyze this review and draft a response."
        ),
        restaurant_id="REST001",
    )

    assert not out.get("__interrupt__")

    analysis = out["review_analysis"]

    assert analysis["risk_level"] == "low"
    assert analysis["requires_approval"] is False
    assert out["approval_status"] == "not_required"


def test_restaurant_search_still_works_after_review_changes():
    graph = build_graph(OfflineLLM())

    out = run(
        graph,
        "day15_search_regression",
        "Find restaurants in Hyderabad",
    )

    assert not out.get("__interrupt__")
    assert "Deccan Spice House" in out["messages"][-1].content
    assert "The Chai Corner" in out["messages"][-1].content
