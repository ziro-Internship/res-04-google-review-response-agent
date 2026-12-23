
"""Restaurant-specific brand guideline retrieval for Day 10."""

import json
import re
from pathlib import Path
from typing import Any


DEFAULT_DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "generated"
    / "brand_guidelines.json"
)


def _tokens(text: str) -> set[str]:
    """Convert text into lowercase searchable words."""
    return set(re.findall(r"\b[a-z0-9]+\b", text.lower()))


def retrieve_guidelines(
    restaurant_id: str,
    query: str = "",
    top_k: int = 4,
    data_path: str | Path | None = None,
) -> str:
    """Retrieve relevant guidelines for one restaurant.

    Rules are ranked by keyword overlap with the user's query.
    Restaurant ID filtering prevents cross-restaurant retrieval.
    """
    if not restaurant_id or not restaurant_id.strip():
        return ""

    path = Path(data_path) if data_path else DEFAULT_DATA_PATH

    if not path.exists():
        raise FileNotFoundError(f"Guidelines file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        records: list[dict[str, Any]] = json.load(file)

    guideline = next(
        (
            item
            for item in records
            if item.get("restaurant_id", "").upper()
            == restaurant_id.strip().upper()
        ),
        None,
    )

    if guideline is None:
        return ""

    rules = guideline.get("rules", [])
    query_tokens = _tokens(query)

    if query_tokens:
        ranked_rules = sorted(
            enumerate(rules),
            key=lambda item: (
                len(_tokens(item[1]) & query_tokens),
                -item[0],
            ),
            reverse=True,
        )
        selected_rules = [
            rule
            for _, rule in ranked_rules[:max(1, top_k)]
            if _tokens(rule) & query_tokens
        ]

        # Keep general brand rules available if no keyword matches.
        if not selected_rules:
            selected_rules = rules[:max(1, top_k)]
    else:
        selected_rules = rules[:max(1, top_k)]

    formatted_rules = "\n".join(
        f"- {rule}" for rule in selected_rules
    )

    return (
        f"Restaurant ID: {guideline['restaurant_id']}\n"
        f"Preferred tone: {guideline.get('tone', 'Professional')}\n"
        f"Language: {guideline.get('language', 'English')}\n"
        f"Relevant brand guidelines:\n{formatted_rules}"
    )
