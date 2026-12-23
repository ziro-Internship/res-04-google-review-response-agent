
"""HTTP API for ReviewAssist (Day 10)."""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from app.graph import build_graph

load_dotenv()

app = FastAPI(title="Google Review Response Agent")

# One graph instance preserves thread memory during application runtime.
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

    # Pass restaurant context when provided.
    input_state = {
        "messages": [
            HumanMessage(content=body.message)
        ]
    }

    if body.restaurant_id:
        input_state["restaurant_id"] = body.restaurant_id

    out = graph.invoke(input_state, config)

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {
        "configurable": {
            "thread_id": body.thread_id
        }
    }

    if not body.approve:
        graph.update_state(
            config,
            {
                "pending_action": None,
                "approved": False,
            },
        )

        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    graph.update_state(
        config,
        {"approved": True},
        as_node="agent",
    )

    out = graph.invoke(None, config)

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }
