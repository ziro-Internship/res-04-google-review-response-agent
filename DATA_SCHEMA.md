# Data schema (Day 3)

# DATA_SCHEMA.md
# RES-04 · Google Review Response Agent

## 1. Overview

This document defines the database schema for the Google Review Response Agent.

The database stores restaurant information, Google customer reviews, sentiment analysis, AI-generated responses, human approval records, and publishing history.

The schema is designed to support:
- Multiple restaurants and Google Business Profile locations.
- Review classification and sentiment analysis.
- Critical complaint detection and escalation.
- Restaurant-specific brand guidelines.
- AI-generated response drafts.
- Human-in-the-loop approval.
- Publishing history and analytics.

**Database:** SQLite for initial development, with PostgreSQL support planned.

---

## 2. Entity Relationship Overview

```text
        RESTAURANTS
             |
             | 1:N
             v
          LOCATIONS
             |
             | 1:N
             v
           REVIEWS
             |
             | 1:1
             v
       REVIEW_ANALYSIS
             
        RESTAURANTS
             |
             | 1:N
             v
       BRAND_GUIDELINES

           REVIEWS
             |
             | 1:N
             v
      RESPONSE_DRAFTS
             |
             | 1:N
             v
      APPROVAL_EVENTS
             
      RESPONSE_DRAFTS
             |
             | 1:N
             v
     PUBLISHING_EVENTS
```

---

## 3. Database Tables

### Table 1: restaurants

Stores the main information about each restaurant or café using the agent.

| Field | Data Type | Description |
|---|---|---|
| restaurant_id | UUID / TEXT | Primary key |
| restaurant_name | VARCHAR | Restaurant name |
| business_type | VARCHAR | Restaurant or Café |
| email | VARCHAR | Owner contact email |
| created_at | TIMESTAMP | Account creation time |
| is_active | BOOLEAN | Account status |

**Sample Row**

| restaurant_id | restaurant_name | business_type | email | is_active |
|---|---|---|---|---|
| REST001 | Urban Bites | Restaurant | owner@urbanbites.example | TRUE |

### Table 2: locations

Stores Google Business Profile locations belonging to restaurants.

| Field | Data Type | Description |
|---|---|---|
| location_id | UUID / TEXT | Primary key |
| restaurant_id | UUID / TEXT | Foreign key referencing restaurants |
| google_location_id | VARCHAR | Google Business Profile location identifier |
| location_name | VARCHAR | Branch name |
| city | VARCHAR | City |
| created_at | TIMESTAMP | Record creation time |

**Sample Row**

| location_id | restaurant_id | google_location_id | location_name | city |
|---|---|---|---|---|
| LOC001 | REST001 | google_loc_001 | Urban Bites Hyderabad | Hyderabad |

### Table 3: reviews

Stores customer reviews retrieved from Google Business Profile.

| Field | Data Type | Description |
|---|---|---|
| review_id | UUID / TEXT | Internal primary key |
| location_id | UUID / TEXT | Foreign key referencing locations |
| google_review_id | VARCHAR | Unique Google review identifier |
| reviewer_name | VARCHAR | Customer display name |
| rating | INTEGER | Rating from 1 to 5 |
| review_text | TEXT | Customer review content |
| review_time | TIMESTAMP | Original review timestamp |
| fetched_at | TIMESTAMP | Time review was retrieved |
| status | VARCHAR | Processing status |

**Sample Rows**

| review_id | location_id | reviewer_name | rating | review_text | status |
|---|---|---|---|---|---|
| REV001 | LOC001 | Rahul | 5 | Excellent food and friendly staff! | fetched |
| REV002 | LOC001 | Priya | 2 | Food was cold and service was slow. | fetched |
| REV003 | LOC001 | Arjun | 1 | I became sick after eating here. | fetched |

**Important:** `google_review_id` must be unique to prevent duplicate review ingestion.

### Table 4: review_analysis

Stores the AI classification and risk analysis of each review.

| Field | Data Type | Description |
|---|---|---|
| analysis_id | UUID / TEXT | Primary key |
| review_id | UUID / TEXT | Foreign key referencing reviews |
| sentiment | VARCHAR | Positive, Neutral, or Negative |
| sentiment_score | FLOAT | Score between -1 and +1 |
| category | VARCHAR | Review classification |
| is_critical | BOOLEAN | Critical complaint indicator |
| risk_reasons | TEXT / JSON | Reasons for escalation |
| analyzed_at | TIMESTAMP | Analysis timestamp |

**Sample Rows**

| analysis_id | review_id | sentiment | sentiment_score | category | is_critical | risk_reasons |
|---|---|---|---|---|---|---|
| AN001 | REV001 | Positive | 0.95 | Positive | FALSE | [] |
| AN002 | REV002 | Negative | -0.75 | Negative | FALSE | ["Slow service"] |
| AN003 | REV003 | Negative | -0.95 | Critical Complaint | TRUE | ["Possible food safety issue"] |

### Table 5: brand_guidelines

Stores restaurant-specific brand voice and communication guidelines used by the RAG system.

| Field | Data Type | Description |
|---|---|---|
| guideline_id | UUID / TEXT | Primary key |
| restaurant_id | UUID / TEXT | Foreign key referencing restaurants |
| document_name | VARCHAR | Brand document name |
| document_content | TEXT | Guideline content |
| tone | VARCHAR | Preferred communication tone |
| created_at | TIMESTAMP | Document creation time |
| updated_at | TIMESTAMP | Last update time |

**Sample Row**

| guideline_id | restaurant_id | document_name | tone |
|---|---|---|---|
| BG001 | REST001 | urban_bites_brand_voice.md | Friendly and professional |

The RAG pipeline uses these documents to retrieve relevant brand instructions before generating responses.

Vector embeddings and document chunk metadata can be maintained separately by the retrieval system.

### Table 6: response_drafts

Stores AI-generated responses and their approval status.

| Field | Data Type | Description |
|---|---|---|
| response_id | UUID / TEXT | Primary key |
| review_id | UUID / TEXT | Foreign key referencing reviews |
| draft_text | TEXT | AI-generated response |
| final_text | TEXT | Owner-edited or approved response |
| approval_status | VARCHAR | Pending, Approved, Rejected |
| approved_by | VARCHAR | Owner identifier |
| created_at | TIMESTAMP | Draft creation time |
| updated_at | TIMESTAMP | Last modification time |
| approved_at | TIMESTAMP | Approval timestamp |

**Sample Row**

| response_id | review_id | draft_text | approval_status |
|---|---|---|---|
| RESP001 | REV001 | Thank you for your kind feedback! We are glad you enjoyed your visit. | Pending |

**Approval Rule:** Any modification to a response after approval must invalidate the previous approval. Only the exact approved text can be published.

### Table 7: approval_events

Maintains an audit trail of human approval actions.

| Field | Data Type | Description |
|---|---|---|
| event_id | UUID / TEXT | Primary key |
| response_id | UUID / TEXT | Foreign key referencing response_drafts |
| action | VARCHAR | Approved, Rejected, Edited |
| previous_text | TEXT | Previous response text |
| updated_text | TEXT | Updated response text |
| performed_by | VARCHAR | Owner identifier |
| created_at | TIMESTAMP | Action timestamp |

**Sample Rows**

| event_id | response_id | action | performed_by |
|---|---|---|---|
| EVT001 | RESP001 | Edited | OWNER001 |
| EVT002 | RESP001 | Approved | OWNER001 |

### Table 8: publishing_events

Tracks the publishing of approved responses to Google Business Profile.

| Field | Data Type | Description |
|---|---|---|
| publishing_id | UUID / TEXT | Primary key |
| response_id | UUID / TEXT | Foreign key referencing response_drafts |
| google_reply_id | VARCHAR | Google reply identifier, if available |
| publishing_status | VARCHAR | Pending, Published, Failed |
| error_message | TEXT | Publishing error details |
| published_at | TIMESTAMP | Publishing timestamp |
| retry_count | INTEGER | Number of retry attempts |

**Sample Row**

| publishing_id | response_id | publishing_status | retry_count |
|---|---|---|---|
| PUB001 | RESP001 | Published | 0 |

Only explicitly approved responses are eligible for publishing.

---

## 4. Relationships

| Parent Table | Child Table | Relationship |
|---|---|---|
| restaurants | locations | One-to-Many |
| locations | reviews | One-to-Many |
| reviews | review_analysis | One-to-One |
| restaurants | brand_guidelines | One-to-Many |
| reviews | response_drafts | One-to-Many |
| response_drafts | approval_events | One-to-Many |
| response_drafts | publishing_events | One-to-Many |

All foreign keys must reference valid parent records.

---

## 5. Review Classification Categories

The agent uses the following categories:

| Category | Description |
|---|---|
| Positive | Customer expresses satisfaction |
| Neutral | Customer provides neutral or mixed feedback |
| Negative | Customer expresses dissatisfaction |
| Critical Complaint | Review contains serious or high-risk concerns |

Examples of critical complaints:
- Food poisoning or suspected food safety issues.
- Hygiene concerns.
- Serious staff behavior complaints.
- Refund-related disputes.
- Other complaints requiring immediate owner attention.

Critical detection should combine AI classification with deterministic rules.

---

## 6. Response Approval Workflow

```text
Customer Review
      |
      v
 Review Analysis
      |
      v
 AI Response Draft
      |
      v
 Owner Reviews Draft
      |
  +---+---+
  |       |
Edit    Approve
  |       |
  v       v
New     Publish
Draft   Response
  |
  v
Fresh Approval
Required
```

A response must never be published without explicit owner approval.

---

## 7. Data Integrity and Validation Rules

1. Every restaurant must have a unique restaurant ID.
2. Every Google Business Profile location must belong to a valid restaurant.
3. Duplicate Google reviews must not be inserted.
4. Review ratings must be between 1 and 5.
5. Sentiment scores must be between -1 and +1.
6. Every analysis record must reference an existing review.
7. Every response draft must reference an existing review.
8. Approval actions must be recorded for auditing.
9. Editing a previously approved response invalidates its approval.
10. Publishing must be restricted to the exact approved response.
11. Critical complaints must be flagged for owner attention.
12. Restaurant data must be isolated between tenants.

---

## 8. Synthetic Data Design

For development and testing, synthetic records will represent realistic restaurant review scenarios.

| Scenario | Rating | Example Review | Expected Classification |
|---|---:|---|---|
| Positive experience | 5 | Amazing food and great atmosphere! | Positive |
| Neutral experience | 3 | Food was okay, but the wait was long. | Neutral |
| Poor service | 2 | Staff were rude and service was slow. | Negative |
| Food safety concern | 1 | I became sick after eating here. | Critical Complaint |
| Hygiene concern | 1 | The dining area was very unhygienic. | Critical Complaint |

Synthetic data will not contain real customer personal information.

---

## 9. Future Improvements

The schema can be extended to support:

- Restaurant owner authentication and role management.
- Multiple restaurant locations.
- Durable agent execution history.
- Review response performance analytics.
- Google Business Profile synchronization logs.
- Detailed LLM evaluation records.
- Database migrations and PostgreSQL deployment.

---

## 10. Summary

This database schema provides the data foundation for the Google Review Response Agent.

It supports the complete workflow from review ingestion and AI analysis to response generation, human approval, publishing, and audit tracking.

**Project Principle: AI drafts. Humans decide.**