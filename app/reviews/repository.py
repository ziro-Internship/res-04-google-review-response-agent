
"""Repository for loading and filtering synthetic customer reviews."""

import json
import re
from pathlib import Path
from typing import Any


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "reviews_mock.json"
)


def load_reviews() -> list[dict[str, Any]]:
    """Load all synthetic reviews from the JSON dataset."""

    if not DATA_FILE.exists():
        return []

    try:
        records = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

    if not isinstance(records, list):
        return []

    return [record for record in records if isinstance(record, dict)]


def get_review(review_id: str) -> dict[str, Any] | None:
    """Retrieve one review using its unique review ID."""

    review_id = str(review_id).strip().upper()

    if not review_id:
        return None

    for review in load_reviews():
        if str(review.get("review_id", "")).upper() == review_id:
            return review

    return None


def _detect_search_intent(search: str) -> tuple[str, int | None]:
    """Interpret common natural-language review search questions."""

    query = search.strip().lower()

    # Show all reviews
    all_patterns = (
        "all customer reviews",
        "all reviews",
        "show all reviews",
        "list all reviews",
    )
    if any(pattern in query for pattern in all_patterns):
        return "all", None

    # Star rating: numeric or written form
    numeric_match = re.search(r"\b([1-5])\s*[- ]?\s*star\b", query)
    if numeric_match:
        return "rating", int(numeric_match.group(1))

    word_ratings = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
    }
    word_match = re.search(
        r"\b(one|two|three|four|five)[- ]star\b",
        query,
    )
    if word_match:
        return "rating", word_ratings[word_match.group(1)]

    # Recent complaints
    if "recent" in query and any(
        word in query for word in ("complaint", "negative", "issue", "problem")
    ):
        return "recent_complaints", None

    # Food quality complaints
    food_terms = (
        "food quality",
        "food complaint",
        "food issue",
        "taste complaint",
        "taste issue",
        "food-related",
    )
    if any(term in query for term in food_terms):
        return "food_quality", None

    # Negative reviews
    if any(
        term in query
        for term in ("negative", "bad review", "poor feedback", "complaint")
    ):
        return "negative", None

    # Positive reviews
    if any(
        term in query
        for term in ("positive", "good review", "happy customer", "praise")
    ):
        return "positive", None

    return "keyword", None


def filter_reviews(
    restaurant_id: str | None = None,
    rating: int | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    """Filter reviews using restaurant, rating, and natural-language search."""

    reviews = load_reviews()

    if restaurant_id:
        restaurant_id = restaurant_id.strip().upper()
        reviews = [
            review
            for review in reviews
            if str(review.get("restaurant_id", "")).upper()
            == restaurant_id
        ]

    if rating is not None:
        reviews = [
            review
            for review in reviews
            if review.get("rating") == rating
        ]

    if not search or not search.strip():
        return reviews

    query = search.strip().lower()
    intent, detected_rating = _detect_search_intent(query)

    if intent == "all":
        return reviews

    if intent == "rating":
        return [
            review for review in reviews
            if review.get("rating") == detected_rating
        ]

    if intent == "negative":
        return [
            review for review in reviews
            if isinstance(review.get("rating"), (int, float))
            and review["rating"] <= 2
        ]

    if intent == "positive":
        return [
            review for review in reviews
            if isinstance(review.get("rating"), (int, float))
            and review["rating"] >= 4
        ]

    if intent == "recent_complaints":
        complaints = [
            review for review in reviews
            if isinstance(review.get("rating"), (int, float))
            and review["rating"] <= 2
        ]
        return sorted(
            complaints,
            key=lambda review: str(review.get("review_date", "")),
            reverse=True,
        )

    if intent == "food_quality":
        food_keywords = (
            "food", "taste", "quality", "flavor", "flavour",
            "cold", "stale", "undercooked", "overcooked",
            "raw", "burnt", "salty", "bland", "oily",
            "portion", "fresh", "dish", "meal", "chicken",
            "rice", "naan", "biryani",
        )

        return [
            review for review in reviews
            if isinstance(review.get("rating"), (int, float))
            and review["rating"] <= 3
            and any(
                keyword in str(review.get("review_text", "")).lower()
                for keyword in food_keywords
            )
        ]

    # Normal keyword search
    return [
        review for review in reviews
        if query in str(review.get("review_text", "")).lower()
        or query in str(review.get("reviewer_name", "")).lower()
    ]


def get_review_statistics(
    restaurant_id: str | None = None,
) -> dict[str, Any]:
    """Calculate basic statistics for the review dashboard."""

    reviews = filter_reviews(restaurant_id=restaurant_id)
    total = len(reviews)

    rating_counts = {
        stars: sum(
            1 for review in reviews
            if review.get("rating") == stars
        )
        for stars in range(1, 6)
    }

    average_rating = (
        round(
            sum(review.get("rating", 0) for review in reviews) / total,
            2,
        )
        if total
        else 0
    )

    return {
        "total_reviews": total,
        "average_rating": average_rating,
        "rating_distribution": rating_counts,
    }
