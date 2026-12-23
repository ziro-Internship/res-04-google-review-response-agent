
"""Day 10 tests: RAG retrieval and conversation memory."""

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver

from app.graph import build_graph
from app.rag.retriever import retrieve_guidelines


class RecordingLLM:
    """Fake LLM that records prompts for testing."""

    def __init__(self):
        self.calls = []

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.calls.append(messages)
        return AIMessage(content="Test response")


def test_retrieves_correct_restaurant_guidelines():
    result = retrieve_guidelines(
        "REST001",
        "food safety hygiene complaint",
    )

    assert "REST001" in result
    assert "food-safety" in result
    assert "owner" in result


def test_unknown_restaurant_returns_empty():
    result = retrieve_guidelines(
        "REST999",
        "food safety",
    )

    assert result == ""


def test_graph_includes_retrieved_guidelines():
    llm = RecordingLLM()
    graph = build_graph(llm=llm)

    graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="We received a food safety complaint."
                )
            ],
            "restaurant_id": "REST001",
        },
        {
            "configurable": {
                "thread_id": "rag-test",
            }
        },
    )

    system_message = llm.calls[0][0]

    assert isinstance(system_message, SystemMessage)
    assert "RETRIEVED RESTAURANT BRAND GUIDELINES" in system_message.content
    assert "food-safety" in system_message.content


def test_conversation_memory_uses_same_thread():
    llm = RecordingLLM()
    graph = build_graph(
        llm=llm,
        checkpointer=MemorySaver(),
    )

    config = {
        "configurable": {
            "thread_id": "memory-test",
        }
    }

    graph.invoke(
        {
            "messages": [
                HumanMessage(content="My restaurant is REST001.")
            ]
        },
        config,
    )

    graph.invoke(
        {
            "messages": [
                HumanMessage(content="What is my restaurant ID?")
            ]
        },
        config,
    )

    second_call_messages = llm.calls[1]

    human_messages = [
        message.content
        for message in second_call_messages
        if isinstance(message, HumanMessage)
    ]

    assert "My restaurant is REST001." in human_messages
    assert "What is my restaurant ID?" in human_messages


def test_conversation_threads_are_isolated():
    llm = RecordingLLM()
    graph = build_graph(
        llm=llm,
        checkpointer=MemorySaver(),
    )

    graph.invoke(
        {
            "messages": [
                HumanMessage(content="I own REST001.")
            ]
        },
        {
            "configurable": {
                "thread_id": "thread-one",
            }
        },
    )

    graph.invoke(
        {
            "messages": [
                HumanMessage(content="Hello.")
            ]
        },
        {
            "configurable": {
                "thread_id": "thread-two",
            }
        },
    )

    second_thread_messages = llm.calls[1]

    human_messages = [
        message.content
        for message in second_thread_messages
        if isinstance(message, HumanMessage)
    ]

    assert "Hello." in human_messages
    assert "I own REST001." not in human_messages
