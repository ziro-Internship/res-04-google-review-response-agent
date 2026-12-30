
"""Repository for loading and filtering synthetic customer reviews."""

import json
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

    return [
        record
        for record in records
        if isinstance(record, dict)
    ]


def get_review(review_id: str) -> dict[str, Any] | None:
    """Retrieve one review using its unique review ID."""

    review_id = review_id.strip().upper()

    if not review_id:
        return None

    for review in load_reviews():
        if review.get("review_id", "").upper() == review_id:
            return review

    return None


def filter_reviews(
    restaurant_id: str | None = None,
    rating: int | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    """Filter reviews by restaurant, star rating, or review text."""

    reviews = load_reviews()

    if restaurant_id:
        restaurant_id = restaurant_id.strip().upper()
        reviews = [
            review
            for review in reviews
            if review.get("restaurant_id", "").upper()
            == restaurant_id
        ]

    if rating is not None:
        reviews = [
            review
            for review in reviews
            if review.get("rating") == rating
        ]

    if search:
        search = search.strip().lower()

        reviews = [
            review
            for review in reviews
            if search in str(review.get("review_text", "")).lower()
            or search in str(review.get("reviewer_name", "")).lower()
        ]

    return reviews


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
            sum(review.get("rating", 0) for review in reviews)
            / total,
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
