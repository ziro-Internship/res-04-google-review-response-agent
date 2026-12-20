
"""Database lookup tool for restaurant records."""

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
    """Load restaurant records from JSON."""
    if not DATA_FILE.exists():
        return []

    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@tool
def database_lookup(restaurant_id: str) -> str:
    """Retrieve a restaurant record using its unique restaurant ID."""

    restaurant_id = restaurant_id.strip().upper()

    if not restaurant_id:
        return "Restaurant ID is required."

    records = _records()

    for record in records:
        if record.get("restaurant_id", "").upper() == restaurant_id:
            return json.dumps(record, ensure_ascii=False)

    return "Restaurant not found."
