
"""Generate synthetic data for the Google Review Response Agent.

Run:
    python scripts/generate_data.py --rows 200 --seed 42

Output:
    data/generated/*.json
"""

import argparse
import json
import os
import random
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv
from faker import Faker
from groq import Groq


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

AS_OF = date(2026, 12, 19)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "generated"

load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


# --------------------------------------------------
# RESTAURANT DATA
# --------------------------------------------------

RESTAURANTS = [
    ("Deccan Spice House", "Restaurant", "Hyderabad", "Madhapur"),
    ("Urban Bites Cafe", "Cafe", "Bengaluru", "Indiranagar"),
    ("The Chai Corner", "Cafe", "Hyderabad", "Kukatpally"),
    ("Biryani Junction", "Restaurant", "Chennai", "T. Nagar"),
    ("Flavours of India", "Restaurant", "Pune", "Viman Nagar"),
]


DISHES = [
    "Hyderabadi Biryani",
    "Paneer Butter Masala",
    "Masala Dosa",
    "Chicken 65",
    "Filter Coffee",
    "Butter Naan",
    "Veg Thali",
]


# --------------------------------------------------
# REVIEW SCENARIOS
# --------------------------------------------------

SCENARIOS = [
    {
        "rating": 5,
        "sentiment": "Positive",
        "category": "Food Quality",
        "risk": "Low",
        "escalate": False,
        "text": "The {dish} was delicious and fresh. The staff were very friendly!",
    },
    {
        "rating": 5,
        "sentiment": "Positive",
        "category": "Service",
        "risk": "Low",
        "escalate": False,
        "text": "Excellent service and beautiful ambience. Had a great experience!",
    },
    {
        "rating": 4,
        "sentiment": "Positive",
        "category": "Food Quality",
        "risk": "Low",
        "escalate": False,
        "text": "Really enjoyed the {dish}. Good value and I will visit again.",
    },
    {
        "rating": 3,
        "sentiment": "Neutral",
        "category": "Waiting Time",
        "risk": "Low",
        "escalate": False,
        "text": "Food was good, but we had to wait longer than expected.",
    },
    {
        "rating": 3,
        "sentiment": "Neutral",
        "category": "Pricing",
        "risk": "Low",
        "escalate": False,
        "text": "The food was okay, but prices seemed slightly high.",
    },
    {
        "rating": 2,
        "sentiment": "Negative",
        "category": "Food Quality",
        "risk": "Medium",
        "escalate": False,
        "text": "The food arrived cold and the overall experience was disappointing.",
    },
    {
        "rating": 2,
        "sentiment": "Negative",
        "category": "Delivery",
        "risk": "Medium",
        "escalate": False,
        "text": "My takeaway order arrived much later than promised.",
    },
    {
        "rating": 2,
        "sentiment": "Negative",
        "category": "Staff Behaviour",
        "risk": "High",
        "escalate": True,
        "text": "A staff member behaved rudely when I asked about my order.",
    },
    {
        "rating": 1,
        "sentiment": "Negative",
        "category": "Food Safety",
        "risk": "Critical",
        "escalate": True,
        "text": "I felt unwell after eating here. Please investigate the food handling.",
    },
    {
        "rating": 1,
        "sentiment": "Negative",
        "category": "Hygiene",
        "risk": "Critical",
        "escalate": True,
        "text": "The dining area looked unhygienic and the tables were not clean.",
    },
    {
        "rating": 1,
        "sentiment": "Negative",
        "category": "Refund Request",
        "risk": "High",
        "escalate": True,
        "text": "My order was incorrect. I want someone to contact me about a refund.",
    },
]


# --------------------------------------------------
# BRAND GUIDELINES
# --------------------------------------------------

BRAND_RULES = [
    "Always thank the customer.",
    "Acknowledge the specific feedback.",
    "Use a friendly, polite and professional tone.",
    "Never argue with customers.",
    "Never disclose private information.",
    "Never promise compensation without owner approval.",
    "Escalate food-safety, hygiene and serious staff complaints to the owner.",
]


# --------------------------------------------------
# GROQ LLM DATA GENERATION
# --------------------------------------------------

def generate_llm_scenarios():
    """Generate synthetic reviews and response templates using Groq."""

    if not GROQ_API_KEY:
        print("Groq API key not found. Using existing templates.")
        return {}

    client = Groq(api_key=GROQ_API_KEY)

    generated_scenarios = {}

    for index, scenario in enumerate(SCENARIOS):

        prompt = f"""
Generate synthetic data for an Indian restaurant review.

Scenario:
Rating: {scenario['rating']}
Sentiment: {scenario['sentiment']}
Category: {scenario['category']}
Risk: {scenario['risk']}

Generate:
1. A realistic customer review.
2. A polite restaurant owner response.

Rules:
- Use natural Indian English.
- Keep both texts concise.
- Use realistic Indian restaurant context.
- Never promise refunds or compensation.
- For serious complaints, acknowledge the issue and mention escalation.
- Do not include real personal information.
- The response must include the placeholders
  {{reviewer_name}} and {{restaurant_name}}.

Return only valid JSON:
{{
    "review_text": "Customer review",
    "response_text": "Restaurant response"
}}
"""

        try:
            result = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                response_format={"type": "json_object"},
            )

            generated = json.loads(
                result.choices[0].message.content
            )

            review_text = generated["review_text"]
            response_text = generated["response_text"]

            if not isinstance(review_text, str) or not review_text.strip():
                raise ValueError("Invalid review text")

            if not isinstance(response_text, str) or not response_text.strip():
                raise ValueError("Invalid response text")

            generated_scenarios[index] = {
                "review_text": review_text.strip(),
                "response_text": response_text.strip(),
            }

            print(f"Groq generated scenario {index + 1}/11")

        except Exception as error:
            print(
                f"Groq generation failed for scenario {index + 1}: {error}"
            )
            print("Using existing template.")

    return generated_scenarios


# --------------------------------------------------
# FALLBACK RESPONSE GENERATION
# --------------------------------------------------

def generate_fallback_response(
    scenario,
    reviewer_name,
    restaurant_name,
):
    """Generate a response using predefined templates."""

    if scenario["sentiment"] == "Positive":

        return (
            f"Thank you for your lovely feedback, {reviewer_name}! "
            f"We're glad you enjoyed your experience at {restaurant_name}. "
            "We hope to welcome you again soon!"
        )

    elif scenario["risk"] in ("High", "Critical"):

        return (
            f"Thank you for bringing this to our attention, {reviewer_name}. "
            "We take this feedback seriously and have shared it with the "
            "appropriate team member. Our team will follow up as needed."
        )

    elif scenario["sentiment"] == "Neutral":

        return (
            f"Thank you for your feedback, {reviewer_name}. "
            "We appreciate your comments and will use them to improve."
        )

    else:

        return (
            f"We're sorry your experience did not meet expectations, "
            f"{reviewer_name}. Thank you for bringing this to our attention. "
            "Our team will review your feedback."
        )


# --------------------------------------------------
# BUILD DATASETS
# --------------------------------------------------

def build_datasets(rows, seed):

    rng = random.Random(seed)

    fake = Faker("en_IN")
    fake.seed_instance(seed)

    # Generate scenario templates using Groq.
    llm_scenarios = generate_llm_scenarios()

    restaurants = []
    locations = []
    brand_guidelines = []

    # Create restaurant, location and guideline records.
    for i, (name, kind, city, area) in enumerate(
        RESTAURANTS, start=1
    ):

        restaurant_id = f"REST{i:03d}"
        location_id = f"LOC{i:03d}"

        restaurants.append({
            "restaurant_id": restaurant_id,
            "name": name,
            "business_type": kind,
            "city": city,
            "area": area,
            "created_at": AS_OF.isoformat(),
        })

        locations.append({
            "location_id": location_id,
            "restaurant_id": restaurant_id,
            "city": city,
            "area": area,
            "country": "India",
            "currency": "INR",
        })

        brand_guidelines.append({
            "guideline_id": f"BG{i:03d}",
            "restaurant_id": restaurant_id,
            "tone": "Friendly, polite and professional",
            "language": "English",
            "rules": BRAND_RULES.copy(),
        })

    reviews = []
    review_analysis = []
    response_drafts = []
    approval_events = []
    publishing_events = []

    start_date = AS_OF - timedelta(days=180)

    # Generate review records.
    for i in range(1, rows + 1):

        restaurant_index = rng.randrange(len(RESTAURANTS))

        restaurant_id = f"REST{restaurant_index + 1:03d}"
        location_id = f"LOC{restaurant_index + 1:03d}"

        restaurant_name = RESTAURANTS[restaurant_index][0]

        scenario_index = rng.randrange(len(SCENARIOS))
        scenario = SCENARIOS[scenario_index]

        review_id = f"REV{i:05d}"
        draft_id = f"DR{i:05d}"

        reviewer_name = fake.first_name()

        # Select Groq-generated review when available.
        if scenario_index in llm_scenarios:

            review_text = llm_scenarios[scenario_index][
                "review_text"
            ]

        else:

            review_text = scenario["text"].format(
                dish=rng.choice(DISHES)
            )

        reviews.append({
            "review_id": review_id,
            "restaurant_id": restaurant_id,
            "location_id": location_id,
            "google_review_id": f"SYNTH-GOOGLE-{i:05d}",
            "reviewer_name": reviewer_name,
            "rating": scenario["rating"],
            "review_text": review_text,
            "review_date": fake.date_between_dates(
                date_start=start_date,
                date_end=AS_OF,
            ).isoformat(),
            "language": "en",
            "source": "synthetic",
            "sample_bill_amount_inr": rng.randrange(
                250, 5001, 50
            ),
        })

        # Synthetic review analysis.
        review_analysis.append({
            "analysis_id": f"AN{i:05d}",
            "review_id": review_id,
            "sentiment": scenario["sentiment"],
            "category": scenario["category"],
            "risk_level": scenario["risk"],
            "requires_escalation": scenario["escalate"],
            "analysis_method": "synthetic_label",
        })

        # Select Groq-generated response when available.
        if scenario_index in llm_scenarios:

            draft_text = llm_scenarios[scenario_index][
                "response_text"
            ]

            draft_text = draft_text.replace(
                "{reviewer_name}", reviewer_name
            )

            draft_text = draft_text.replace(
                "{restaurant_name}", restaurant_name
            )

            generation_method = "groq"

        else:

            draft_text = generate_fallback_response(
                scenario,
                reviewer_name,
                restaurant_name,
            )

            generation_method = "template"

        # Serious complaints always require human approval.
        if scenario["risk"] in ("High", "Critical"):

            status = "Pending"

        else:

            status = rng.choices(
                ["Pending", "Approved", "Rejected"],
                weights=[50, 40, 10],
                k=1,
            )[0]

        response_drafts.append({
            "draft_id": draft_id,
            "review_id": review_id,
            "restaurant_id": restaurant_id,
            "draft_text": draft_text,
            "generation_method": generation_method,
            "status": status,
        })

        # Simulated approval events.
        if status in ("Approved", "Rejected"):

            approval_events.append({
                "approval_event_id": (
                    f"APR{len(approval_events) + 1:05d}"
                ),
                "review_id": review_id,
                "draft_id": draft_id,
                "decision": status,
                "actor": "synthetic_owner",
                "is_simulated": True,
            })

        # Simulated publishing events.
        if status == "Approved":

            publishing_events.append({
                "publishing_event_id": (
                    f"PUB{len(publishing_events) + 1:05d}"
                ),
                "review_id": review_id,
                "draft_id": draft_id,
                "status": "simulated_published",
                "platform": "Google Business Profile",
                "is_simulated": True,
            })

    datasets = {
        "restaurants": restaurants,
        "locations": locations,
        "reviews": reviews,
        "review_analysis": review_analysis,
        "brand_guidelines": brand_guidelines,
        "response_drafts": response_drafts,
        "approval_events": approval_events,
        "publishing_events": publishing_events,
    }

    validate_datasets(datasets)

    return datasets


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

def validate_datasets(data):

    restaurant_ids = {
        row["restaurant_id"]
        for row in data["restaurants"]
    }

    location_ids = {
        row["location_id"]
        for row in data["locations"]
    }

    review_ids = {
        row["review_id"]
        for row in data["reviews"]
    }

    drafts = {
        row["draft_id"]: row
        for row in data["response_drafts"]
    }

    assert len(review_ids) == len(data["reviews"])

    assert all(
        row["restaurant_id"] in restaurant_ids
        for row in data["locations"]
    )

    assert all(
        row["restaurant_id"] in restaurant_ids
        for row in data["brand_guidelines"]
    )

    assert all(
        row["location_id"] in location_ids
        for row in data["reviews"]
    )

    assert all(
        row["review_id"] in review_ids
        for row in data["review_analysis"]
    )

    assert all(
        row["review_id"] in review_ids
        for row in data["response_drafts"]
    )

    assert all(
        row["draft_id"] in drafts
        for row in data["approval_events"]
    )

    assert all(
        row["draft_id"] in drafts
        for row in data["publishing_events"]
    )

    # High and Critical risk drafts must remain Pending.
    assert all(
        draft["status"] == "Pending"
        for draft in data["response_drafts"]
        if next(
            (
                analysis["risk_level"]
                for analysis in data["review_analysis"]
                if analysis["review_id"] == draft["review_id"]
            ),
            None,
        ) in ("High", "Critical")
    )

    # Only approved drafts can be published.
    assert all(
        drafts[row["draft_id"]]["status"] == "Approved"
        for row in data["publishing_events"]
    )


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="Generate synthetic restaurant review data."
    )

    parser.add_argument("--rows", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()

    if args.rows <= 0:
        parser.error("--rows must be greater than zero")

    datasets = build_datasets(
        args.rows,
        args.seed,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    for name, records in datasets.items():

        output_path = OUTPUT_DIR / f"{name}.json"

        output_path.write_text(
            json.dumps(
                records,
                indent=2,
                ensure_ascii=False,
            ) + "\n",
            encoding="utf-8",
        )

        print(f"{name}: {len(records)} records")

    print(
        f"\nGenerated {sum(len(v) for v in datasets.values())} total records."
    )


if __name__ == "__main__":
    main()
