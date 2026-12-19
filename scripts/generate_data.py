"""Day 4: make synthetic (fake) data for your agent. Never use real people's data."""

import argparse
import json
import random
from pathlib import Path
from datetime import datetime, timezone

from faker import Faker

fake = Faker("en_IN")

CITIES = {
    "Hyderabad": ["Madhapur", "Gachibowli", "Kukatpally", "Jubilee Hills"],
    "Bengaluru": ["Indiranagar", "Whitefield", "Koramangala"],
    "Chennai": ["T Nagar", "Velachery", "Anna Nagar"],
    "Mumbai": ["Andheri", "Bandra", "Powai"],
    "Pune": ["Hinjewadi", "Kothrud", "Viman Nagar"]
}

RESTAURANTS = [
    "Deccan Spice House",
    "Urban Bites Cafe",
    "The Chai Corner",
    "Biryani Junction",
    "Flavours of India"
]

SCENARIOS = [
    {
        "rating": 5,
        "category": "Positive",
        "text": "Amazing food! The {dish} was delicious and the staff were very friendly.",
        "critical": False,
        "reason": []
    },
    {
        "rating": 5,
        "category": "Positive",
        "text": "Had a wonderful experience. Great ambience and excellent service.",
        "critical": False,
        "reason": []
    },
    {
        "rating": 4,
        "category": "Positive",
        "text": "Really enjoyed the food. Loved the {dish}. Will visit again!",
        "critical": False,
        "reason": []
    },
    {
        "rating": 3,
        "category": "Neutral",
        "text": "Food was okay, but the waiting time was longer than expected.",
        "critical": False,
        "reason": []
    },
    {
        "rating": 3,
        "category": "Neutral",
        "text": "Average experience. The food was good but prices felt a little high.",
        "critical": False,
        "reason": []
    },
    {
        "rating": 2,
        "category": "Negative",
        "text": "The food arrived cold and the service was very slow.",
        "critical": False,
        "reason": ["Slow service"]
    },
    {
        "rating": 2,
        "category": "Negative",
        "text": "Staff were rude and did not respond properly to our concerns.",
        "critical": True,
        "reason": ["Staff behavior"]
    },
    {
        "rating": 1,
        "category": "Critical Complaint",
        "text": "I became sick after eating here. I am concerned about food safety.",
        "critical": True,
        "reason": ["Possible food safety issue"]
    },
    {
        "rating": 1,
        "category": "Critical Complaint",
        "text": "The restaurant was unhygienic and the dining area was dirty.",
        "critical": True,
        "reason": ["Hygiene concern"]
    },
    {
        "rating": 1,
        "category": "Critical Complaint",
        "text": "I requested a refund but nobody helped me resolve the issue.",
        "critical": True,
        "reason": ["Refund request"]
    }
]

DISHES = [
    "Hyderabadi Biryani",
    "Paneer Butter Masala",
    "Masala Dosa",
    "Chicken 65",
    "Butter Naan",
    "Filter Coffee",
    "Mysore Pak"
]


def make_rows(n, seed=42):
    Faker.seed(seed)
    random.seed(seed)

    now = datetime.now(timezone.utc).isoformat()

    restaurants = []
    locations = []
    brand_guidelines = []

    for i, name in enumerate(RESTAURANTS, start=1):
        restaurant_id = f"REST{i:03d}"
        location_id = f"LOC{i:03d}"
        city = list(CITIES.keys())[(i - 1) % len(CITIES)]

        restaurants.append({
            "restaurant_id": restaurant_id,
            "restaurant_name": name,
            "business_type": "Restaurant" if i % 2 else "Cafe",
            "email": f"owner{i}@example.com",
            "is_active": True
        })

        locations.append({
            "location_id": location_id,
            "restaurant_id": restaurant_id,
            "google_location_id": f"SYNTH-LOCATION-{i:03d}",
            "location_name": f"{name} - {city}",
            "city": city,
            "area": random.choice(CITIES[city])
        })

        brand_guidelines.append({
            "guideline_id": f"BG{i:03d}",
            "restaurant_id": restaurant_id,
            "document_name": f"{name.lower().replace(' ', '_')}_brand_voice.md",
            "tone": "Friendly, warm and professional",
            "document_content": (
                f"Respond to customers of {name} in a friendly, "
                "respectful and professional tone. "
                "Acknowledge specific feedback. Never argue with customers. "
                "Escalate serious complaints to the owner."
            )
        })

    reviews = []
    review_analysis = []
    response_drafts = []
    approval_events = []
    publishing_events = []

    for i in range(1, n + 1):

        restaurant_index = random.randrange(len(RESTAURANTS))
        scenario = random.choice(SCENARIOS)

        review_id = f"REV{i:05d}"
        location_id = f"LOC{restaurant_index + 1:03d}"
        response_id = f"RESP{i:05d}"

        review_text = scenario["text"].format(
            dish=random.choice(DISHES)
        )

        rating = scenario["rating"]
        category = scenario["category"]

        sentiment = (
            "Positive" if rating >= 4
            else "Neutral" if rating == 3
            else "Negative"
        )

        sentiment_score = round(
            max(-1, min(1, (rating - 3) / 2 + random.uniform(-0.1, 0.1))),
            2
        )

        review_time = fake.date_time_between(
            start_date="-180d",
            end_date="now",
            tzinfo=timezone.utc
        ).isoformat()

        reviews.append({
            "review_id": review_id,
            "location_id": location_id,
            "google_review_id": f"SYNTH-REVIEW-{i:05d}",
            "reviewer_name": fake.name(),
            "rating": rating,
            "review_text": review_text,
            "review_time": review_time,
            "fetched_at": now,
            "status": "analyzed",
            "sample_bill_amount_inr": random.randrange(250, 5001, 50)
        })

        review_analysis.append({
            "analysis_id": f"AN{i:05d}",
            "review_id": review_id,
            "sentiment": sentiment,
            "sentiment_score": sentiment_score,
            "category": category,
            "is_critical": scenario["critical"],
            "risk_reasons": scenario["reason"],
            "analyzed_at": now
        })

        draft = (
            f"Thank you for sharing your feedback. "
            f"We appreciate you taking the time to review us. "
            f"Your comments about '{review_text[:55]}' "
            f"will be shared with our team."
        )

        if scenario["critical"]:
            approval_status = "Pending"
        else:
            approval_status = random.choices(
                ["Pending", "Approved", "Rejected"],
                weights=[50, 40, 10]
            )[0]

        response_drafts.append({
            "response_id": response_id,
            "review_id": review_id,
            "draft_text": draft,
            "final_text": draft if approval_status == "Approved" else None,
            "approval_status": approval_status,
            "approved_by": "OWNER001" if approval_status == "Approved" else None,
            "created_at": now,
            "updated_at": now,
            "approved_at": now if approval_status == "Approved" else None
        })

        if approval_status in ["Approved", "Rejected"]:
            approval_events.append({
                "event_id": f"EVT{i:05d}",
                "response_id": response_id,
                "action": approval_status,
                "previous_text": draft,
                "updated_text": draft,
                "performed_by": "OWNER001",
                "created_at": now
            })

        if approval_status == "Approved":
            publishing_events.append({
                "publishing_id": f"PUB{i:05d}",
                "response_id": response_id,
                "google_reply_id": f"SYNTH-REPLY-{i:05d}",
                "publishing_status": "Published",
                "error_message": None,
                "published_at": now,
                "retry_count": 0
            })

    return {
        "restaurants": restaurants,
        "locations": locations,
        "reviews": reviews,
        "review_analysis": review_analysis,
        "brand_guidelines": brand_guidelines,
        "response_drafts": response_drafts,
        "approval_events": approval_events,
        "publishing_events": publishing_events
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--rows", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()

    if args.rows <= 0:
        parser.error("--rows must be greater than zero")

    output = Path(__file__).resolve().parents[1] / "data" / "sample.json"
    output.parent.mkdir(parents=True, exist_ok=True)

    data = make_rows(args.rows, args.seed)

    output.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"\nSynthetic dataset generated: {output}")

    for table, records in data.items():
        print(f"{table}: {len(records)} records")