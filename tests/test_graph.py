
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, text):
    config = {"configurable": {"thread_id": thread}}
    return graph.invoke(
        {"messages": [HumanMessage(content=text)]},
        config,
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

    # Verify that execution paused for human approval.
    assert "__interrupt__" in out

    approval_request = out["__interrupt__"][0].value

    assert approval_request["type"] == "human_approval_required"
    assert approval_request["sensitive_actions"][0]["name"] == "send_message"

    # Approve and resume the interrupted graph.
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

    # Reject the requested action.
    out = graph.invoke(
        Command(resume={"approved": False}),
        config,
    )

    assert out.get("approval_status") == "rejected"

    # Confirm the message was not sent.
    assert not any(
        "(demo) message to Ravi" in str(message.content)
        for message in out["messages"]
    )


def test_plain_question_gets_an_answer():
    graph = build_graph(OfflineLLM())

    out = run(graph, "t4", "hello")

    assert out["messages"][-1].content
