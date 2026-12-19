# Data card (Day 4)

# DATA CARD
## RES-04 · Google Review Response Agent

### 1. Dataset Overview

This dataset contains synthetic restaurant and café customer reviews created for developing and testing the Google Review Response Agent.

It represents customer feedback from Indian restaurants and cafés, with realistic names, locations, review ratings, complaint scenarios and response approval records.

### 2. Purpose

The dataset is designed to test:

- Google review data processing.
- Customer sentiment classification.
- Positive, Neutral, Negative and Critical Complaint detection.
- Food safety and hygiene complaint escalation.
- Restaurant-specific response generation.
- Human approval workflows.
- Response publishing and analytics.

### 3. Data Generation Method

The dataset is generated using:

- **Python:** Main data generation logic.
- **Faker (`en_IN`):** Synthetic Indian customer names and dates.
- **LLM-assisted examples:** Review text scenarios covering realistic restaurant experiences.
- **Python Random:** Ratings, locations, amounts and record generation.

The generator uses a fixed random seed (`42`) to make the output reproducible.

Command:

```bash
python scripts/generate_data.py --rows 200 --seed 42
```

### 4. Dataset Structure

The generated file is:

`data/sample.json`

It contains the following collections:

| Collection | Description |
|---|---|
| restaurants | Restaurant and café information |
| locations | Restaurant branch and location details |
| reviews | Synthetic customer reviews |
| review_analysis | Sentiment and complaint classification |
| brand_guidelines | Restaurant-specific communication guidelines |
| response_drafts | AI-generated response examples |
| approval_events | Human approval and rejection records |
| publishing_events | Synthetic publishing history |

### 5. Data Characteristics

| Attribute | Description |
|---|---|
| Customer names | Faker-generated Indian names |
| Cities | Hyderabad, Bengaluru, Chennai, Mumbai and Pune |
| Local context | Indian restaurant dishes and neighbourhoods |
| Currency | Indian Rupees (₹) |
| Review ratings | 1–5 stars |
| Sentiment | Positive, Neutral, Negative |
| Review categories | Positive, Neutral, Negative, Critical Complaint |
| Risk detection | Food safety, hygiene, staff behavior and refund requests |
| Data format | JSON |
| Default review count | 200 |

### 6. Synthetic Data Examples

| Rating | Review Scenario | Expected Category |
|---|---|---|
| 5 | Amazing Hyderabadi Biryani and friendly staff! | Positive |
| 3 | Food was okay, but the waiting time was long. | Neutral |
| 2 | The food arrived cold and service was slow. | Negative |
| 1 | I became sick after eating here. | Critical Complaint |
| 1 | The dining area was unhygienic. | Critical Complaint |

### 7. Privacy and Safety

- No real customer records are used.
- Customer names are generated using Faker.
- Email addresses use reserved example domains.
- Google review and location identifiers are synthetic placeholders.
- No real Google Business Profile data is included.
- No real customer phone numbers or addresses are stored.

### 8. Limitations

This dataset is intended for development and testing, not production use.

Known limitations:

- Synthetic reviews cannot represent every real customer experience.
- Review language and sentiment may not cover all regional variations.
- Synthetic customer names may coincidentally match real people.
- Google Business Profile API responses may contain additional fields.
- Generated approval and publishing records do not represent actual Google actions.
- Sample bill amounts are synthetic context and are not guaranteed to be available through Google reviews.
- The dataset does not fully represent real-world review distribution.

### 9. Intended Usage

The dataset can be used for:

- Agent workflow development.
- Classification testing.
- Risk detection testing.
- Prompt engineering.
- RAG and response generation experiments.
- Human-in-the-loop workflow testing.
- Evaluation dataset preparation.

### 10. Reproducibility

The dataset can be regenerated with:

```bash
python scripts/generate_data.py --rows 200 --seed 42
```

Changing the seed produces a different synthetic dataset.

---

**Project:** RES-04 — Google Review Response Agent

**Internship:** Ziro.digital 20-Day Agent Internship

**Data Principle:** Synthetic data only. Never commit real customer information.