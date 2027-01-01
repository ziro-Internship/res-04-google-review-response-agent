
"""Modern full-width Streamlit dashboard for ReviewAssist."""

# =========================================================
# PROJECT IMPORT PATH
# =========================================================

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =========================================================
# IMPORTS
# =========================================================

import os
import json
from html import escape
from uuid import uuid4

import httpx
import streamlit as st

from app.reviews.dashboard import render_review_queue
from app.ui.landing import render_landing_page
from app.client_config import load_client_config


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
# BACKEND CONFIGURATION
# =========================================================

def get_backend_api_url():
    """
    Resolve the FastAPI URL from environment configuration.

    Supports:
    - Local development: http://127.0.0.1:8000
    - Render public URL: https://your-api.onrender.com
    - Hostname with port: hostname:10000
    - Complete HTTPS URL
    """

    api_url = os.getenv(
        "BACKEND_API_URL",
        "http://127.0.0.1:8000",
    ).strip().rstrip("/")

    if not api_url:
        raise RuntimeError(
            "BACKEND_API_URL is not configured."
        )

    if not api_url.startswith(("http://", "https://")):
        api_url = f"https://{api_url}"

    return api_url.rstrip("/")


API_URL = get_backend_api_url()

# =========================================================
# ACTIVE CLIENT CONFIGURATION — DAY 17
# =========================================================

CLIENT_CONFIG = load_client_config()

DEFAULT_RESTAURANT_ID = CLIENT_CONFIG["restaurant_id"]
CLIENT_NAME = CLIENT_CONFIG["client_name"]


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Full-width ReviewAssist workspace */
    html,
    body,
    [data-testid="stAppViewContainer"],
    .stApp,
    .stMain {
        background: #f4f7ff !important;
    }

    .block-container {
        max-width: none !important;
        width: 100% !important;
        padding-top: 1.35rem !important;
        padding-left: clamp(1rem, 2.2vw, 2.25rem) !important;
        padding-right: clamp(1rem, 2.2vw, 2.25rem) !important;
        padding-bottom: 7rem !important;
    }

    [data-testid="stHeader"] {
        background: #f4f7ff !important;
        box-shadow: none !important;
    }

    [data-testid="stToolbar"] {
        background: transparent !important;
    }

    [data-testid="stAppViewContainer"] > .main {
        background: #f4f7ff !important;
    }

    .stMain h1,
    .stMain h2,
    .stMain h3,
    .stMain h4 {
        color: #172b4d !important;
        font-weight: 800 !important;
    }

    .stMain p,
    .stMain li,
    .stMain label {
        color: #263650 !important;
    }

    .stMain [data-testid="stMarkdownContainer"] p {
        color: #475569 !important;
        line-height: 1.8;
    }

    [data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid #e4eaf3;
        box-shadow: 8px 0 30px rgba(23, 43, 77, 0.025);
    }

    [data-testid="stSidebar"] * {
        color: #52627a;
    }

    [data-testid="stSidebar"] h3 {
        color: #172554 !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #52627a !important;
    }

    .brand {
        font-size: 27px;
        font-weight: 800;
        color: #172554 !important;
        letter-spacing: -1px;
    }

    .brand span {
        color: #2563eb !important;
    }

    .sidebar-caption {
        color: #7a8799 !important;
        font-size: 12px;
        margin-bottom: 25px;
    }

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

    [data-testid="stSidebar"] [data-testid="stTextInput"] input {
        background: #ffffff !important;
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        border: 1px solid #cbd8ea !important;
    }

    [data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
        color: #8491a5 !important;
        -webkit-text-fill-color: #8491a5 !important;
    }

    [data-testid="stSidebar"] [data-testid="stTextInput"] label {
        color: #52627a !important;
        font-weight: 700;
    }

    .main-header {
        background: #ffffff !important;
        border: 1px solid #e7ebf2;
        border-radius: 15px;
        padding: 20px 24px;
        margin-bottom: 16px;
        box-shadow: 0 8px 28px rgba(20, 40, 80, 0.045);
        position: relative;
        overflow: hidden;
    }

    .main-header::before {
        content: "";
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 4px;
        background: #2563eb;
    }

    .main-title {
        font-size: 30px;
        font-weight: 800;
        color: #17233b !important;
        letter-spacing: -1.2px;
    }

    .main-subtitle {
        color: #64748b !important;
        font-size: 14px;
        margin-top: 7px;
        line-height: 1.7;
    }

    .status-card {
        background: #ffffff !important;
        border: 1px solid #e7ebf2;
        border-radius: 14px;
        padding: 14px 16px;
        min-height: 96px;
        box-shadow: 0 6px 20px rgba(20, 40, 80, 0.035);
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

    .welcome-card {
        background: #172b50 !important;
        border: 1px solid #233f6d;
        border-radius: 16px;
        padding: 25px;
        margin: 20px 0;
        box-shadow: 0 12px 32px rgba(23, 43, 77, 0.10);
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

    .stMain .stButton > button {
        color: #17365f !important;
        background: #ffffff !important;
        border: 1px solid #d9e2ef !important;
        border-radius: 10px !important;
        min-height: 44px;
        font-weight: 600 !important;
        transition: all 0.2s ease;
        box-shadow: 0 3px 10px rgba(20, 40, 80, 0.025);
    }

    .stMain .stButton > button:hover {
        color: #ffffff !important;
        background: #2563eb !important;
        border-color: #2563eb !important;
        transform: translateY(-1px);
    }

    .stMain .stButton > button p {
        color: inherit !important;
        font-weight: 600 !important;
    }

    [data-testid="stChatMessage"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 14px;
        padding: 17px;
        margin-bottom: 14px;
        width: 100%;
        box-shadow: 0 5px 16px rgba(20, 40, 80, 0.025);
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

    /* Matching bottom chat dock */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: #f4f7ff !important;
        border-top: 1px solid #e1e9f8 !important;
        box-shadow: none !important;
    }

    [data-testid="stBottom"]::before {
        background: linear-gradient(
            90deg,
            #dbeafe,
            #eff6ff,
            #e0e7ff
        ) !important;
    }

    [data-testid="stBottom"] [data-testid="stChatInput"] {
        background: #ffffff !important;
        border: 1px solid #c7d7f2 !important;
        border-radius: 16px !important;
        box-shadow: 0 5px 22px rgba(37, 99, 235, 0.09) !important;
    }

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

    [data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid #dce3ee !important;
        border-radius: 12px !important;
        overflow: hidden;
        box-shadow: 0 4px 14px rgba(20, 40, 80, 0.025);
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

    [data-testid="stSidebar"] .stButton > button {
        color: #17365f !important;
        background: #ffffff !important;
        border: 1px solid #dce5ef !important;
        border-radius: 10px;
        min-height: 42px;
        box-shadow: 0 3px 10px rgba(20, 40, 80, 0.025);
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        color: #ffffff !important;
        background: #2563eb !important;
        border-color: #2563eb !important;
    }

    .dashboard-footer {
        text-align: center;
        color: #8491a5 !important;
        font-size: 11px;
        padding: 20px 5px 8px 5px;
    }

    .stMain [data-testid="stVerticalBlock"] {
        opacity: 1 !important;
        filter: none !important;
    }

    .stMain h1,
    .stMain h2,
    .stMain h3,
    .stMain p,
    .stMain label,
    .stMain strong,
    .stMain [data-testid="stMetricValue"],
    .stMain [data-testid="stMetricLabel"] {
        opacity: 1 !important;
        filter: none !important;
    }

    .stMain [data-testid="stMarkdownContainer"] {
        opacity: 1 !important;
        filter: none !important;
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e4eaf3;
        border-radius: 13px;
        padding: 14px 16px;
        min-height: 92px;
        box-shadow: 0 6px 18px rgba(20, 40, 80, 0.035);
    }

    [data-testid="stMetricValue"] {
        color: #172554 !important;
        font-size: 26px !important;
        font-weight: 800 !important;
    }

    [data-testid="stMetricLabel"] {
        color: #8792a5 !important;
        font-weight: 750;
    }

    [data-testid="stSelectbox"] > div,
    [data-testid="stTextInput"]:not([data-testid="stSidebar"] *) > div {
        border-radius: 10px;
    }

    [data-baseweb="select"] > div {
        min-height: 43px;
        background: #ffffff !important;
        color: #172554 !important;
        border: 1px solid #cbd8ea !important;
        border-radius: 10px !important;
        box-shadow: 0 3px 10px rgba(20, 40, 80, 0.025);
    }

    [data-testid="stContainer"] {
        border-radius: 13px;
    }

    [data-testid="stProgress"] > div > div {
        background: #2563eb !important;
        border-radius: 999px;
    }

    [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        color: #172554 !important;
        border: 1px solid #cbd8ea !important;
        border-radius: 10px !important;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
        border-width: 1px;
    }

    .sidebar-brand-row {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 3px;
    }

    .sidebar-brand-mark {
        width: 38px;
        height: 38px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 38px;
        border-radius: 10px;
        background: #2563eb;
        color: #ffffff;
        box-shadow: 0 8px 18px rgba(37, 99, 235, 0.16);
    }

    .sidebar-brand-mark svg {
        width: 20px;
        height: 20px;
    }

    .sidebar-panel {
        background: #ffffff;
        border: 1px solid #e4eaf3;
        border-radius: 12px;
        padding: 14px;
        margin: 10px 0;
        box-shadow: 0 5px 16px rgba(20, 40, 80, 0.035);
    }

    .sidebar-panel-title {
        color: #172554;
        font-size: 12px;
        font-weight: 850;
        margin-bottom: 5px;
    }

    .sidebar-panel-copy {
        color: #64748b;
        font-size: 11px;
        line-height: 1.55;
    }

    .workspace-name {
        color: #172554;
        font-size: 15px;
        font-weight: 800;
        margin-top: 8px;
        line-height: 1.35;
    }

    .workspace-id {
        color: #2563eb;
        font-size: 10px;
        font-weight: 850;
        letter-spacing: 0.4px;
        margin-top: 4px;
    }

    .connection-row {
        display: flex;
        align-items: flex-start;
        gap: 9px;
    }

    .system-status-panel {
        padding: 15px;
    }

    .system-status-divider {
        height: 1px;
        background: #edf1f6;
        margin: 12px 0;
    }

    .system-status-section-title {
        color: #172554;
        font-size: 11px;
        font-weight: 850;
        margin-bottom: 7px;
    }

    .system-status-icon {
        width: 28px;
        height: 28px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 28px;
        border-radius: 8px;
        background: #eff6ff;
        color: #2563eb;
    }

    .system-status-icon svg {
        width: 15px;
        height: 15px;
    }

    .connection-dot {
        width: 9px;
        height: 9px;
        flex: 0 0 9px;
        border-radius: 50%;
        margin-top: 4px;
    }

    .connection-dot.connected {
        background: #16a34a;
        box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.10);
    }

    .connection-dot.disconnected {
        background: #dc2626;
        box-shadow: 0 0 0 4px rgba(220, 38, 38, 0.10);
    }

    .conversation-meta {
        display: grid;
        grid-template-columns: 1fr;
        gap: 5px;
        margin-top: 8px;
    }

    .conversation-meta-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        color: #64748b;
        font-size: 11px;
    }

    .conversation-meta-row strong {
        color: #172554;
        font-size: 11px;
    }

    .status-active {
        color: #166534;
        background: #dcfce7;
        border-radius: 999px;
        padding: 4px 7px;
        font-size: 9px;
        font-weight: 850;
    }

    .assistant-capabilities {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 10px;
    }

    .assistant-capability {
        color: #2563eb;
        background: #eff6ff;
        border: 1px solid #dbeafe;
        border-radius: 999px;
        padding: 5px 7px;
        font-size: 9px;
        font-weight: 800;
    }

    @media (max-width: 900px) {
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        .main-title {
            font-size: 25px;
        }

        .status-value {
            font-size: 16px;
        }
    }

        /* =========================================
       RESTAURANT SEARCH TABLE — PREMIUM STYLE
       ========================================= */

    .stMain [data-testid="stMarkdownContainer"] table {
        width: 100% !important;
        border-collapse: collapse !important;
        background: #ffffff !important;
        color: #263650 !important;
        border: 1px solid #d7e2f1 !important;
        border-radius: 10px !important;
        margin: 16px 0 !important;
    }

    .stMain [data-testid="stMarkdownContainer"] table thead th {
        background: #eaf1ff !important;
        color: #17365f !important;
        -webkit-text-fill-color: #17365f !important;
        font-size: 14px !important;
        font-weight: 800 !important;
        text-align: left !important;
        padding: 14px 16px !important;
        border: 1px solid #d7e2f1 !important;
        opacity: 1 !important;
    }

    .stMain [data-testid="stMarkdownContainer"] table tbody td {
        background: #ffffff !important;
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        padding: 14px 16px !important;
        border: 1px solid #d7e2f1 !important;
        opacity: 1 !important;
    }

    .stMain [data-testid="stMarkdownContainer"] table tbody tr:nth-child(even) td {
        background: #f7faff !important;
    }

    .stMain [data-testid="stMarkdownContainer"] table tbody tr:hover td {
        background: #edf4ff !important;
    }

    .stMain [data-testid="stMarkdownContainer"] table strong {
        color: #172b4d !important;
        -webkit-text-fill-color: #172b4d !important;
        font-weight: 800 !important;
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

if "show_landing_page" not in st.session_state:
    st.session_state.show_landing_page = True

if "selected_restaurant_id" not in st.session_state:
    st.session_state.selected_restaurant_id = DEFAULT_RESTAURANT_ID


# =========================================================
# LANDING PAGE
# =========================================================

if st.session_state.show_landing_page:
    render_landing_page(
        restaurant_id=st.session_state.selected_restaurant_id,
    )
    st.stop()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand-row">
            <div class="sidebar-brand-mark">
                <svg viewBox="0 0 24 24" fill="none" stroke="white"
                     stroke-width="1.8" stroke-linecap="round"
                     stroke-linejoin="round">
                    <path d="M21 15a4 4 0 0 1-4 4H8l-5 3V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4Z"/>
                    <path d="M8 9h8M8 13h5"/>
                </svg>
            </div>
            <div>
                <div class="brand">REVIEW<span>ASSIST</span></div>
                <div class="sidebar-caption">
                    AI-Powered Google Review Management
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    api_url = API_URL

    restaurant_id = st.session_state.selected_restaurant_id.strip()

    backend_online = False

    try:
        health = httpx.get(
            f"{api_url}/health",
            timeout=5,
        )
        backend_online = bool(
            health.is_success and health.json().get("ok")
        )
    except (httpx.HTTPError, ValueError):
        backend_online = False

    restaurant_name = restaurant_id or "No restaurant selected"
    restaurants_path = PROJECT_ROOT / "data" / "generated" / "restaurants.json"

    if restaurants_path.exists():
        try:
            restaurants = json.loads(
                restaurants_path.read_text(encoding="utf-8")
            )
            selected = next(
                (
                    item
                    for item in restaurants
                    if str(item.get("restaurant_id", "")).upper()
                    == restaurant_id.upper()
                ),
                None,
            )
            if selected:
                restaurant_name = str(selected.get("name", restaurant_name))
        except (json.JSONDecodeError, OSError):
            pass

    st.markdown(
        f"""
        <div class="sidebar-panel">
            <div class="sidebar-panel-title">Restaurant Workspace</div>
            <div class="sidebar-panel-copy">
                Manage customer feedback and AI-generated responses for your restaurant.
            </div>
            <div class="workspace-name">{escape(restaurant_name)}</div>
            <div class="workspace-id">{escape(restaurant_id or "Not selected")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown("**System Status**")

        icon_col, status_col = st.columns([0.15, 0.85])
        with icon_col:
            st.markdown("●")
        with status_col:
            st.markdown(
                "<div style='color:#172554;font-size:12px;font-weight:850;'>"
                "Backend Connection"
                "</div>",
                unsafe_allow_html=True,
            )
            if backend_online:
                st.success("Backend Connected")
                st.caption("ReviewAssist services are running.")
            else:
                st.error("Backend Disconnected")
                st.caption("Check your backend connection.")

        st.markdown("---")
        st.markdown("**Current Conversation**")

        session_col, status_col = st.columns(2)
        with session_col:
            st.caption("Session ID")
            st.markdown(
                f"**{escape(st.session_state.thread_id[:8])}**"
            )
        with status_col:
            st.caption("Status")
            st.success("Active")

    if st.button(
        "＋ New Conversation",
        use_container_width=True,
        key="new_conversation_sidebar",
    ):
        st.session_state.thread_id = str(uuid4())
        st.session_state.messages = []
        st.session_state.pending_action = None
        st.session_state.suggested_prompt = None
        st.rerun()

    st.markdown(
        """
        <div class="sidebar-panel">
            <div class="sidebar-panel-title">Meet ReviewAssist AI</div>
            <div class="sidebar-panel-copy">
                Your Intelligent Review Management Assistant
            </div>
            <div class="sidebar-panel-copy" style="margin-top:7px;">
                Analyze customer feedback, understand sentiment, detect critical
                complaints, and generate personalized review responses using
                restaurant-specific brand guidelines.
            </div>
            <div class="assistant-capabilities">
                <span class="assistant-capability">Intelligent Review Analysis</span>
                <span class="assistant-capability">AI Response Drafting</span>
                <span class="assistant-capability">Human Approval</span>
            </div>
            <div class="sidebar-panel-copy" style="margin-top:9px;">
                <strong>Human managers remain in control of every important decision.</strong>
            </div>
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
        <div class="main-title">REVIEWASSIST</div>
        <div class="main-subtitle">
            AI-Powered Google Review Management
        </div>
        <div class="main-subtitle" style="color:#2563eb!important;font-weight:800;margin-top:4px;">
            AI drafts. Humans decide.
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
    safe_restaurant_name = escape(restaurant_name)

    st.markdown(
        f"""
        <div class="status-card">
            <div class="status-label">
                RESTAURANT WORKSPACE
            </div>
            <div class="status-value">
                {safe_restaurant_name}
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
# REVIEW MANAGEMENT
# =========================================================

render_review_queue(restaurant_id)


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

    pending = st.session_state.pending_action or {}

    # Extract approval details safely.
    action_args = pending.get("args", {})

    if not isinstance(action_args, dict):
        action_args = {}

    risk_level = str(
        action_args.get("risk_level", "High")
    ).upper()

    reason = str(
        action_args.get(
            "reason",
            "This review requires management approval."
        )
    )

    draft_response = str(
        action_args.get("draft_response", "")
    )

    st.markdown("---")

    st.markdown(
        """
        <div class="approval-card">
            <div class="approval-title">
                ⚠️ Human Approval Required
            </div>
            <div class="approval-description">
                A sensitive customer review has been detected.
                Please examine the risk and proposed response
                before making a decision.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Risk assessment
    st.markdown("### Review Risk Assessment")

    risk_colors = {
        "LOW": "🟢",
        "MEDIUM": "🟡",
        "HIGH": "🟠",
        "CRITICAL": "🔴",
    }

    risk_icon = risk_colors.get(
        risk_level,
        "⚠️",
    )

    st.markdown(
        f"**Risk level:** {risk_icon} {risk_level}"
    )

    st.warning(reason)

    # Proposed response
    st.markdown("### Proposed Review Response")

    if draft_response.strip():

        st.info(draft_response)

    else:

        st.warning(
            "No response draft is available. "
            "Please review this case manually."
        )

    st.caption(
        "This is an AI-generated draft. "
        "Approval does not publish anything to Google."
    )

    # Approval and rejection buttons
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
            "Approval action processed.",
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
            "✓ Approve Draft",
            type="primary",
            use_container_width=True,
            key="approve_review_draft",
        ):

            try:

                submit_approval(True)

            except httpx.HTTPError as exc:

                st.error(
                    f"Approval failed: {exc}"
                )

    with reject_col:

        if st.button(
            "✕ Reject Draft",
            use_container_width=True,
            key="reject_review_draft",
        ):

            try:

                submit_approval(False)

            except httpx.HTTPError as exc:

                st.error(
                    f"Rejection failed: {exc}"
                )


# =========================================================
# GLOBAL CHAT INPUT
# =========================================================

prompt = st.chat_input(
    "Ask ReviewAssist: search restaurants, analyze feedback or draft a review response...",
    disabled=bool(st.session_state.pending_action),
)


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
        <br>
        Demonstration uses synthetic review data.
        No live Google reviews are accessed or published.
    </div>
    """,
    unsafe_allow_html=True,
)
