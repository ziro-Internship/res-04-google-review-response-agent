
"""Restaurant search tool for ReviewAssist."""

import json
import re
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
def search_restaurants(query: str) -> str:
    """
    Search and list restaurants or cafes by name, city, or area.

    ALWAYS use this tool when a user asks to find, search, show,
    or list restaurants or cafes.

    Examples:
    - Find restaurants in Hyderabad -> Hyderabad
    - Show cafes in Bengaluru -> Bengaluru
    - Restaurants near Madhapur -> Madhapur
    - Find Deccan Spice House -> Deccan Spice House

    Do not use lookup_record for restaurant searches.
    Returns up to 5 matching restaurant records as JSON.
    """

    query = str(query or "").lower().strip()

    if not query:
        return "[]"

    records = _records()

    # Remove natural-language instructions and common
    # misspellings of restaurant-related search words.
    stopwords = {
        "find", "show", "search", "get", "list",
        "me", "the", "in", "at", "near", "for",
        "restaurants", "restaurant",
        "restarunt", "restarunts",
        "restarants", "restarants",
        "restuarant", "restuarants",
        "resturant", "resturants",
        "restraunt", "restraunts",
        "restruant", "restruants",
        "resturent", "resturents",
        "cafes", "cafe",
        "please", "want", "to", "looking", "of",
        "best", "all"
    }

    words = re.findall(r"[a-z0-9]+", query)

    keywords = [
        word for word in words
        if word not in stopwords
    ]

    if not keywords:
        return "[]"

    results = []

    for restaurant in records:
        searchable_text = " ".join([
            str(restaurant.get("name", "")),
            str(restaurant.get("city", "")),
            str(restaurant.get("area", ""))
        ]).lower()

        # Match all meaningful keywords against the
        # restaurant name, city, and area.
        if all(word in searchable_text for word in keywords):
            results.append(restaurant)

    return json.dumps(results[:5], ensure_ascii=False)
