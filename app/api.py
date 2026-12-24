
"""HTTP API for ReviewAssist (Day 11)."""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.graph import build_graph

load_dotenv()

app = FastAPI(title="Google Review Response Agent")

# One graph instance preserves conversation memory.
graph = build_graph()


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)
    restaurant_id: str | None = Field(default=None, max_length=50)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = {
        "configurable": {
            "thread_id": body.thread_id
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

    # Check whether LangGraph paused for approval.
    interrupts = out.get("__interrupt__", [])

    if interrupts:
        request = interrupts[0].value

        return {
            "reply": request["message"],
            "pending_action": (
                request["sensitive_actions"][0]
            ),
            "approval_required": True,
        }

    return {
        "reply": out["messages"][-1].content,
        "pending_action": None,
        "approval_required": False,
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {
        "configurable": {
            "thread_id": body.thread_id
        }
    }

    # Resume the interrupted graph with the human decision.
    out = graph.invoke(
        Command(
            resume={
                "approved": body.approve
            }
        ),
        config,
    )

    return {
        "reply": (
            out["messages"][-1].content
            if out.get("messages")
            else "Action cancelled."
        ),
        "pending_action": None,
        "approval_status": out.get("approval_status"),
    }
