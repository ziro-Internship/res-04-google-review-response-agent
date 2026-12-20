
"""Restaurant search tool."""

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
    """Load restaurant records."""
    if not DATA_FILE.exists():
        return []

    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@tool
def search_restaurants(query: str) -> str:
    """Search restaurants by name, city, or area. Returns at most 5 matches."""

    query = query.strip().lower()

    if not query:
        return "[]"

    records = _records()

    results = [
        restaurant
        for restaurant in records
        if query in restaurant.get("name", "").lower()
        or query in restaurant.get("city", "").lower()
        or query in restaurant.get("area", "").lower()
    ]

    return json.dumps(results[:5], ensure_ascii=False)
