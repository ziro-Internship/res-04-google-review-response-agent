
"""HTTP API for ReviewAssist with Langfuse observability."""

from dotenv import load_dotenv

# Load environment variables before initializing Langfuse.
load_dotenv()

from fastapi import FastAPI
from langchain_core.messages import HumanMessage, ToolMessage
from langgraph.types import Command
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from pydantic import BaseModel, Field

from app.graph import build_graph


# --------------------------------------------------
# LANGFUSE CONFIGURATION
# --------------------------------------------------

langfuse = get_client()
langfuse_handler = CallbackHandler()


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(title="Google Review Response Agent")

graph = build_graph()


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)
    restaurant_id: str | None = Field(default=None, max_length=50)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {"ok": True}


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat")
def chat(body: ChatIn):

    config = {
        "configurable": {
            "thread_id": body.thread_id
        },
        "callbacks": [langfuse_handler],
        "run_name": "ReviewAssist Chat",
        "metadata": {
            "thread_id": body.thread_id,
            "restaurant_id": body.restaurant_id or "unknown"
        }
    }

    input_state = {
        "messages": [
            HumanMessage(content=body.message)
        ]
    }

    if body.restaurant_id:
        input_state["restaurant_id"] = body.restaurant_id

    out = graph.invoke(input_state, config)

    interrupts = out.get("__interrupt__", [])

    if interrupts:

        request = interrupts[0].value

        return {
            "reply": request["message"],
            "pending_action": request["sensitive_actions"][0],
            "approval_required": True,
        }

    return {
        "reply": out["messages"][-1].content,
        "pending_action": None,
        "approval_required": False,
    }


# --------------------------------------------------
# HUMAN APPROVAL ENDPOINT
# --------------------------------------------------

@app.post("/approve")
def approve(body: ApproveIn):

    config = {
        "configurable": {
            "thread_id": body.thread_id
        },
        "callbacks": [langfuse_handler],
        "run_name": "ReviewAssist Human Approval",
        "metadata": {
            "thread_id": body.thread_id
        }
    }

    out = graph.invoke(
        Command(
            resume={
                "approved": body.approve
            }
        ),
        config,
    )

    messages = out.get("messages", [])

    # Find the actual tool execution result.
    tool_result = next(
        (
            message
            for message in reversed(messages)
            if isinstance(message, ToolMessage)
        ),
        None,
    )

    if tool_result:
        reply = tool_result.content

    elif messages:
        reply = messages[-1].content

    else:
        reply = "Action cancelled."

    return {
        "reply": reply,
        "pending_action": None,
        "approval_status": out.get("approval_status"),
    }
