
"""HTTP API for ReviewAssist with Langfuse observability."""

from dotenv import load_dotenv

# Load environment variables before initializing Langfuse.
load_dotenv()

from fastapi import FastAPI, HTTPException
from langchain_core.messages import ToolMessage, HumanMessage
from langgraph.types import Command
from langfuse import get_client
from langfuse.langchain import CallbackHandler
from pydantic import BaseModel, Field

from app.auth import authenticate, authentication_configured
from app.auth import register_user
from app.graph import build_graph


# --------------------------------------------------
# LANGFUSE CONFIGURATION
# --------------------------------------------------

langfuse = get_client()
langfuse_handler = CallbackHandler()


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="Google Review Response Agent",
    description=(
        "ReviewAssist - AI-powered Google Review "
        "Analysis and Response Management"
    ),
    version="1.0.0",
)

graph = build_graph()


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)
    restaurant_id: str | None = Field(
        default=None,
        max_length=50,
    )


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=1024)


class SignupIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=1024)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {"ok": True}


# --------------------------------------------------
# DEMO AUTHENTICATION
# --------------------------------------------------

@app.post("/login")
def login(body: LoginIn):
    if not authenticate(body.email, body.password):
        raise HTTPException(
            status_code=401,
            detail={
                "authenticated": False,
                "configured": authentication_configured(),
                "error": "Invalid email or password.",
            },
        )

    return {
        "authenticated": True,
        "configured": True,
        "email": body.email.strip(),
        "error": None,
    }


@app.post("/signup")
def signup(body: SignupIn):
    success, result = register_user(body.email, body.password)

    if not success:
        raise HTTPException(
            status_code=409 if "exists" in result else 400,
            detail={
                "created": False,
                "error": result,
            },
        )

    return {
        "created": True,
        "authenticated": True,
        "email": result,
        "error": None,
    }


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat")
def chat(body: ChatIn):

    config = {
        "configurable": {
            "thread_id": body.thread_id,
        },
        "callbacks": [langfuse_handler],
        "run_name": "ReviewAssist Chat",
        "metadata": {
            "thread_id": body.thread_id,
            "restaurant_id": body.restaurant_id or "unknown",
        },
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

    # Human approval is required.
    if interrupts:
        request = interrupts[0].value

        return {
            "reply": request["message"],
            "pending_action": request["sensitive_actions"][0],
            "approval_required": True,
        }

    messages = out.get("messages", [])

    reply = (
        messages[-1].content
        if messages
        else "No response generated."
    )

    return {
        "reply": reply,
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
            "thread_id": body.thread_id,
        },
        "callbacks": [langfuse_handler],
        "run_name": "ReviewAssist Human Approval",
        "metadata": {
            "thread_id": body.thread_id,
        },
    }

    # Resume the interrupted graph after the human decision.
    out = graph.invoke(
        Command(
            resume={
                "approved": body.approve,
            }
        ),
        config,
    )

    messages = out.get("messages", [])
    approval_status = out.get("approval_status")

    # Identify whether this was a structured review-draft approval.
    review_analysis = out.get("review_analysis") or {}

    is_review_draft_approval = (
        review_analysis.get("requires_approval") is True
        and approval_status in {"approved", "rejected"}
    )

    if is_review_draft_approval and messages:

        # Review approval creates a new AIMessage.
        # Never return an older restaurant-search ToolMessage.
        reply = messages[-1].content

    else:

        # Preserve the existing sensitive-tool approval workflow.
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
        "approval_status": approval_status,
    }
