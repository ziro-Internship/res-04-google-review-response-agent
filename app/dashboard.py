
"""Modern full-width Streamlit dashboard for ReviewAssist."""

from html import escape
from uuid import uuid4

import httpx
import streamlit as st


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ReviewAssist | AI Dashboard",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    /* GLOBAL */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp,
    [data-testid="stMain"] {
        background: #f4f7fb !important;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.8rem;
        padding-bottom: 7rem;
    }

    /* MAIN HEADINGS */
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4 {
        color: #172b4d !important;
        font-weight: 800 !important;
    }

    [data-testid="stMain"] p,
    [data-testid="stMain"] li,
    [data-testid="stMain"] label {
        color: #263650 !important;
    }

    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p {
        color: #475569 !important;
        line-height: 1.8;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #101b35 0%,
            #1b3155 100%
        ) !important;
        border-right: 1px solid #263959;
    }

    [data-testid="stSidebar"] * {
        color: #edf3ff;
    }

    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #edf3ff !important;
    }

    .brand {
        font-size: 27px;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -1px;
    }

    .brand span {
        color: #62a5ff !important;
    }

    .sidebar-caption {
        color: #aabbd5 !important;
        font-size: 12px;
        margin-bottom: 25px;
    }

    /* ALL TEXT INPUTS */
    [data-testid="stTextInput"] input {
        background: #ffffff !important;
        color: #172b4d !important;
        -webkit-text-fill-color: #172b4d !important;
        caret-color: #2563eb !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        min-height: 43px;
        font-size: 14px !important;
    }

    [data-testid="stTextInput"] input::placeholder {
        color: #8491a5 !important;
        -webkit-text-fill-color: #8491a5 !important;
        opacity: 1 !important;
    }

    [data-testid="stTextInput"] input:focus {
        border: 1px solid #2563eb !important;
        box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.12) !important;
    }

    /* SIDEBAR INPUT OVERRIDE */
    [data-testid="stSidebar"] [data-testid="stTextInput"] input {
        background: #223452 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid #496184 !important;
    }

    [data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
        color: #b7c5da !important;
        -webkit-text-fill-color: #b7c5da !important;
    }

    [data-testid="stSidebar"] [data-testid="stTextInput"] label {
        color: #edf3ff !important;
    }

    /* MAIN HEADER */
    .main-header {
        background: #ffffff !important;
        border: 1px solid #e7ebf2;
        border-radius: 17px;
        padding: 24px 28px;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(20, 40, 80, 0.04);
    }

    .main-title {
        font-size: 28px;
        font-weight: 800;
        color: #17233b !important;
        letter-spacing: -1px;
    }

    .main-subtitle {
        color: #64748b !important;
        font-size: 14px;
        margin-top: 7px;
        line-height: 1.7;
    }

    /* STATUS CARDS */
    .status-card {
        background: #ffffff !important;
        border: 1px solid #e7ebf2;
        border-radius: 13px;
        padding: 17px;
        min-height: 105px;
        overflow-wrap: anywhere;
    }

    .status-label {
        color: #8792a5 !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.7px;
    }

    .status-value {
        color: #17233b !important;
        font-size: 19px;
        font-weight: 700;
        margin-top: 8px;
        overflow-wrap: anywhere;
    }

    .status-description {
        color: #64748b !important;
        font-size: 12px;
        margin-top: 4px;
        line-height: 1.5;
    }

    /* WELCOME CARD */
    .welcome-card {
        background: linear-gradient(
            120deg,
            #172b50,
            #28548d
        ) !important;
        border-radius: 17px;
        padding: 25px;
        margin: 20px 0;
    }

    .welcome-card h3 {
        color: #ffffff !important;
        font-size: 22px;
        margin: 0 0 10px 0;
    }

    .welcome-card p {
        color: #e1ebfa !important;
        font-size: 14px;
        line-height: 1.8;
        margin: 0;
    }

    /* CHAT SECTION HEADINGS */
    .chat-section-title {
        color: #172b4d !important;
        font-size: 27px;
        font-weight: 800;
        margin-top: 12px;
        margin-bottom: 8px;
    }

    .chat-section-description {
        color: #52627a !important;
        font-size: 14px;
        line-height: 1.8;
        margin-bottom: 15px;
    }

    .try-asking-title {
        color: #172b4d !important;
        font-size: 18px;
        font-weight: 800;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    /* TRY ASKING BUTTONS */
    [data-testid="stMain"] .stButton > button {
        color: #17365f !important;
        background: #ffffff !important;
        border: 1px solid #d9e2ef !important;
        border-radius: 11px !important;
        min-height: 44px;
        font-weight: 600 !important;
        transition: all 0.2s ease;
    }

    [data-testid="stMain"] .stButton > button:hover {
        color: #ffffff !important;
        background: #244c83 !important;
        border-color: #244c83 !important;
    }

    [data-testid="stMain"] .stButton > button p {
        color: inherit !important;
        font-weight: 600 !important;
    }

    /* CHAT MESSAGES */
    [data-testid="stChatMessage"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 15px;
        padding: 17px;
        margin-bottom: 14px;
        width: 100%;
    }

    [data-testid="stChatMessage"] p {
        color: #263650 !important;
        line-height: 1.8;
        overflow-wrap: anywhere;
        white-space: pre-wrap;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        max-width: 100%;
        overflow-wrap: anywhere;
    }

    /* CHAT INPUT - MAIN SEARCH / MESSAGE BAR */
    [data-testid="stChatInput"] {
        background: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 16px !important;
        box-shadow: 0 5px 22px rgba(20, 40, 80, 0.10);
        padding: 5px !important;
    }

    [data-testid="stChatInput"] > div {
        background: #ffffff !important;
        border-radius: 13px !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #17233b !important;
        -webkit-text-fill-color: #17233b !important;
        background: #ffffff !important;
        caret-color: #2563eb !important;
        font-family: 'Inter', sans-serif;
        font-size: 15px !important;
        line-height: 1.6;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #8491a5 !important;
        -webkit-text-fill-color: #8491a5 !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"]:focus-within {
        border: 1px solid #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.10) !important;
    }

    [data-testid="stChatInput"] button {
        color: #ffffff !important;
        background: #2457c5 !important;
        border-radius: 10px !important;
    }

    [data-testid="stChatInput"] button:hover {
        background: #173f9a !important;
    }

    /* CAPABILITIES EXPANDER */
    [data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid #dce3ee !important;
        border-radius: 14px !important;
        overflow: hidden;
    }

    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background: #ffffff !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span {
        color: #172b4d !important;
        font-weight: 700 !important;
    }

    [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stExpander"] .stCaption,
    [data-testid="stExpander"] .stCaption p {
        color: #52627a !important;
    }

    [data-testid="stExpander"] strong {
        color: #172b4d !important;
        font-weight: 800 !important;
    }

    .capability-card {
        background: #f8faff;
        border: 1px solid #e3eaf5;
        border-radius: 12px;
        padding: 16px;
        min-height: 105px;
        margin-bottom: 12px;
    }

    .capability-title {
        color: #172b4d !important;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .capability-description {
        color: #52627a !important;
        font-size: 12px;
        line-height: 1.7;
    }

    /* APPROVAL */
    .approval-card {
        background: #fff9eb !important;
        border: 1px solid #f1d48d;
        border-radius: 14px;
        padding: 18px;
        margin: 15px 0;
    }

    .approval-title {
        color: #875d08 !important;
        font-weight: 700;
        font-size: 17px;
    }

    .approval-description {
        color: #896d35 !important;
        font-size: 13px;
        margin-top: 7px;
        line-height: 1.7;
    }

    /* SIDEBAR BUTTON */
    [data-testid="stSidebar"] .stButton > button {
        color: #ffffff !important;
        background: #29466e !important;
        border: 1px solid #49658a !important;
        border-radius: 10px;
        min-height: 42px;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #3b5f8e !important;
    }

    /* FOOTER */
    .dashboard-footer {
        text-align: center;
        color: #8491a5 !important;
        font-size: 11px;
        padding: 20px 5px 8px 5px;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_action" not in st.session_state:
    st.session_state.pending_action = None

if "suggested_prompt" not in st.session_state:
    st.session_state.suggested_prompt = None


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">Review<span>Assist</span></div>
        <div class="sidebar-caption">
            AI-powered Google Review Management
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Restaurant Workspace")

    api_url = st.text_input(
        "Backend API URL",
        value="http://127.0.0.1:8000",
        help="Address of your running FastAPI backend.",
    ).strip().rstrip("/")

    restaurant_id = st.text_input(
        "Restaurant ID",
        value="REST001",
        help="Enter the restaurant ID for this conversation.",
    ).strip()

    st.markdown("---")
    st.markdown("### Backend Connection")

    backend_online = False

    try:
        health = httpx.get(
            f"{api_url}/health",
            timeout=3,
        )

        if health.is_success and health.json().get("ok"):
            backend_online = True
            st.success("Backend Connected")
        else:
            st.error("Backend Health Check Failed")

    except httpx.HTTPError:
        st.error("Backend Offline")

    st.markdown("---")
    st.markdown("### Conversation")

    st.caption(
        f"Session: {st.session_state.thread_id[:8]}..."
    )

    if st.button(
        "＋ New Conversation",
        use_container_width=True,
    ):
        st.session_state.thread_id = str(uuid4())
        st.session_state.messages = []
        st.session_state.pending_action = None
        st.session_state.suggested_prompt = None
        st.rerun()

    st.markdown("---")

    st.markdown(
        """
        <div style="
            font-size:12px;
            color:#aabbd5;
            line-height:2;
        ">
            <b>REVIEWASSIST AI</b><br>
            Google Review Response Agent<br><br>
            <span style="color:#62a5ff;">
                AI drafts. Humans decide.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# MAIN HEADER
# =========================================================

st.markdown(
    """
    <div class="main-header">
        <div class="main-title">
            Review Management Dashboard
        </div>
        <div class="main-subtitle">
            Your intelligent assistant for restaurant reviews,
            customer feedback and personalized responses.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# STATUS CARDS
# =========================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="status-card">
            <div class="status-label">AI ASSISTANT</div>
            <div class="status-value">ReviewAssist AI</div>
            <div class="status-description">
                Your review management assistant
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    safe_restaurant_id = escape(
        restaurant_id or "Not selected"
    )

    st.markdown(
        f"""
        <div class="status-card">
            <div class="status-label">
                RESTAURANT WORKSPACE
            </div>
            <div class="status-value">
                {safe_restaurant_id}
            </div>
            <div class="status-description">
                Active restaurant ID
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    status = (
        "Connected"
        if backend_online
        else "Disconnected"
    )

    st.markdown(
        f"""
        <div class="status-card">
            <div class="status-label">BACKEND STATUS</div>
            <div class="status-value">{status}</div>
            <div class="status-description">
                FastAPI connection
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.write("")


# =========================================================
# CHAT HEADER
# =========================================================

st.markdown(
    """
    <div class="chat-section-title">
        💬 ReviewAssist AI
    </div>
    <div class="chat-section-description">
        Search restaurants, understand customer feedback,
        and generate personalized review responses.
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# WELCOME SCREEN
# =========================================================

if not st.session_state.messages:

    st.markdown(
        """
        <div class="welcome-card">
            <h3>Welcome to ReviewAssist 👋</h3>
            <p>
                Your AI-powered restaurant review assistant.
                Ask me to search restaurants, analyze customer feedback,
                or draft a professional response to a Google review.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="try-asking-title">
            Try asking
        </div>
        """,
        unsafe_allow_html=True,
    )

    suggestions = [
        "Find restaurants in Hyderabad",
        "Show me restaurant REST001",
        "Help me respond to a negative review",
    ]

    suggestion_cols = st.columns(3)

    for index, suggestion in enumerate(suggestions):

        with suggestion_cols[index]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.suggested_prompt = suggestion
                st.rerun()


# =========================================================
# CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =========================================================
# AGENT CAPABILITIES
# =========================================================

with st.expander(
    "⚡ Explore ReviewAssist capabilities",
    expanded=False,
):

    capability_cols = st.columns(2)

    with capability_cols[0]:

        st.markdown(
            """
            <div class="capability-card">
                <div class="capability-title">
                    🔎 Restaurant Search
                </div>
                <div class="capability-description">
                    Find restaurants by name, city or area.
                </div>
            </div>

            <div class="capability-card">
                <div class="capability-title">
                    💬 Review Responses
                </div>
                <div class="capability-description">
                    Generate personalized customer responses.
                </div>
            </div>

            <div class="capability-card">
                <div class="capability-title">
                    🧠 Sentiment Analysis
                </div>
                <div class="capability-description">
                    Understand positive and negative feedback.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with capability_cols[1]:

        st.markdown(
            """
            <div class="capability-card">
                <div class="capability-title">
                    🛡️ Human Approval
                </div>
                <div class="capability-description">
                    Review sensitive actions before proceeding.
                </div>
            </div>

            <div class="capability-card">
                <div class="capability-title">
                    📚 Brand Guidelines
                </div>
                <div class="capability-description">
                    Keep replies aligned with restaurant identity.
                </div>
            </div>

            <div class="capability-card">
                <div class="capability-title">
                    🤝 Responsible AI
                </div>
                <div class="capability-description">
                    AI drafts. Humans decide.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# HUMAN APPROVAL CENTER
# =========================================================

if st.session_state.pending_action:

    st.markdown("---")

    st.markdown(
        """
        <div class="approval-card">
            <div class="approval-title">
                ⚠️ Human Approval Required
            </div>
            <div class="approval-description">
                The agent is waiting for your decision.
                Review the action before proceeding.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(
        "View pending action details",
        expanded=True,
    ):
        st.json(st.session_state.pending_action)

    approve_col, reject_col = st.columns(2)

    def submit_approval(approved):

        response = httpx.post(
            f"{api_url}/approve",
            json={
                "thread_id": st.session_state.thread_id,
                "approve": approved,
            },
            timeout=60,
        )

        response.raise_for_status()

        data = response.json()

        reply = data.get(
            "reply",
            "Action processed.",
        )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": reply,
            }
        )

        st.session_state.pending_action = None
        st.rerun()

    with approve_col:

        if st.button(
            "✓ Approve Action",
            type="primary",
            use_container_width=True,
        ):

            try:
                submit_approval(True)

            except httpx.HTTPError as exc:
                st.error(f"Approval failed: {exc}")

    with reject_col:

        if st.button(
            "✕ Reject Action",
            use_container_width=True,
        ):

            try:
                submit_approval(False)

            except httpx.HTTPError as exc:
                st.error(f"Rejection failed: {exc}")


# =========================================================
# GLOBAL CHAT INPUT
# =========================================================

prompt = st.chat_input(
    "Ask ReviewAssist: search restaurants, analyze feedback or draft a review response...",
    disabled=bool(st.session_state.pending_action),
)


# Handle suggestion button prompts.

if st.session_state.suggested_prompt:

    prompt = st.session_state.suggested_prompt
    st.session_state.suggested_prompt = None


# =========================================================
# SEND MESSAGE TO FASTAPI
# =========================================================

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    payload = {
        "thread_id": st.session_state.thread_id,
        "message": prompt,
    }

    if restaurant_id:
        payload["restaurant_id"] = restaurant_id

    try:

        with st.spinner(
            "ReviewAssist is analyzing your request..."
        ):

            response = httpx.post(
                f"{api_url}/chat",
                json=payload,
                timeout=90,
            )

            response.raise_for_status()

            data = response.json()

        reply = data.get(
            "reply",
            "The agent returned an empty response.",
        )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": reply,
            }
        )

        if data.get("approval_required"):

            st.session_state.pending_action = data.get(
                "pending_action"
            )

        st.rerun()

    except httpx.HTTPStatusError as exc:

        st.error(
            f"API Error {exc.response.status_code}: "
            f"{exc.response.text}"
        )

    except httpx.HTTPError as exc:

        st.error(
            f"Could not reach the backend: {exc}"
        )


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="dashboard-footer">
        ReviewAssist AI · Google Review Response Agent ·
        AI drafts. Humans decide.
    </div>
    """,
    unsafe_allow_html=True,
)
