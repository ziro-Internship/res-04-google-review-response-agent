
"""Example tools for ReviewAssist."""

import json
from pathlib import Path

from langchain_core.tools import tool


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "generated"
    / "restaurants.json"
)


def _records() -> list[dict]:
    """Load restaurant records from generated JSON data."""

    if not DATA_FILE.exists():
        return []

    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@tool
def lookup_record(query: str) -> str:
    """
    Look up a specific existing restaurant record.

    Use this tool for individual record lookups.
    Do not use it to search or list restaurants by city or area.
    For restaurant searches, use search_restaurants.
    """

    q = query.strip().lower()

    if not q:
        return "[]"

    hits = [
        record
        for record in _records()
        if q in record.get("name", "").lower()
        or q in record.get("city", "").lower()
    ]

    return json.dumps(hits[:5], ensure_ascii=False)


@tool
def send_message(to: str, text: str) -> str:
    """
    Send a message to a person.

    This action requires human approval before execution.
    """

    # Demo implementation.
    # Connect WhatsApp, Telegram, or email here later.

    return f"(demo) message to {to}: {text}"
