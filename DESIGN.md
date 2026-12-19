# RES-04 — Google Review Response Agent
## LangGraph Agent Architecture & Workflow Design

**Day:** 5  
**Date:** 2026-12-18  
**Framework:** LangGraph  
**Language:** Python  

---

## 1. Project Overview

The Google Review Response Agent is an AI-powered assistant designed to help restaurant and café owners manage customer reviews.

The agent analyzes customer reviews, identifies sentiment and potential risks, retrieves restaurant-specific brand guidelines, and generates personalized response drafts.

Human approval is mandatory before publishing any response to Google Business Profile.

**Core Principle: AI drafts. Humans decide.**

## 2. Agent Architecture

The system follows a state-based workflow orchestrated using LangGraph.

Main components:

1. Review ingestion
2. Review classification
3. Sentiment and risk analysis
4. Brand guideline retrieval using RAG
5. AI response generation
6. Risk evaluation
7. Human approval
8. Response publishing
9. Analytics and audit logging

## 3. LangGraph Workflow Diagram

```mermaid
flowchart TD
    A([Start]) --> B[Fetch Google Reviews]
    B --> C[Validate Review Data]
    C --> D[Analyze Sentiment and Classify Review]
    D --> E[Detect Risk and Severity]

    E --> F{Risk Evaluation}

    F -->|Critical or High| G[Escalate to Restaurant Owner]
    F -->|Normal or Low| H[Retrieve Brand Guidelines using RAG]

    G --> I[Generate Response Draft]
    H --> I

    I --> J[Validate AI Response]
    J --> K{Response Valid?}

    K -->|No| L[Regenerate Response]
    L --> J

    K -->|Yes| M[Human Approval Required]

    M --> N{Owner Decision}

    N -->|Edit| O[Update Response Draft]
    O --> M

    N -->|Reject| P[Record Rejection]
    P --> Z([End])

    N -->|Approve| Q[Verify Approval and Final Text]
    Q --> R[Publish to Google Business Profile]

    R --> S{Publishing Successful?}
    S -->|Yes| T[Save Publishing Event and Analytics]
    S -->|No| U[Log Error and Retry]
    U --> V{Retry Limit Reached?}
    V -->|No| R
    V -->|Yes| W[Mark Publishing Failed]
    W --> Z

    T --> Z
```

## 4. LangGraph State Design

The agent maintains a shared state that passes information between nodes.

Proposed state structure:

| State Field | Data Type | Description |
|---|---|---|
| restaurant_id | str | Restaurant identifier |
| location_id | str | Google Business Profile location |
| review_id | str | Customer review identifier |
| review_text | str | Original customer review |
| rating | int | Review rating from 1 to 5 |
| sentiment | str | Positive, Neutral, Negative |
| category | str | Review classification |
| risk_level | str | Low, Medium, High, Critical |
| risk_reasons | list | Reasons for escalation |
| brand_guidelines | str | Retrieved brand instructions |
| response_draft | str | AI-generated response |
| final_response | str | Owner-approved response |
| approval_status | str | Pending, Approved, Rejected |
| owner_feedback | str | Owner edits or feedback |
| publishing_status | str | Pending, Published, Failed |
| error_message | str | Error details |
| retry_count | int | Number of publishing retries |

The state will be implemented using a Python TypedDict.

## 5. Agent Nodes

Each node performs one specific task.

| Node | Responsibility |
|---|---|
| fetch_reviews | Fetch new reviews from Google Business Profile |
| validate_review | Validate incoming review data |
| analyze_review | Analyze sentiment and classify the review |
| detect_risk | Identify serious complaints and assign risk levels |
| retrieve_guidelines | Retrieve restaurant-specific brand guidelines using RAG |
| generate_response | Generate personalized responses using an LLM |
| validate_response | Check response quality and safety |
| escalate_review | Flag serious complaints for owner attention |
| human_approval | Wait for explicit owner approval |
| update_response | Apply owner edits and require fresh approval |
| publish_response | Publish the exact approved response |
| handle_error | Record failures and manage retry logic |
| save_analytics | Store workflow and publishing information |

## 6. Tools Used by the Agent

The LangGraph nodes interact with external tools and services.

| Tool | Purpose |
|---|---|
| Google Business Profile API | Fetch reviews and publish approved replies |
| Sentiment Analysis / LLM | Analyze customer feedback |
| Risk Detection | Identify critical complaints |
| FAISS Vector Store | Retrieve relevant brand guidelines |
| Groq / OpenAI API | Generate personalized responses |
| Database Tool | Read and write review and response records |
| Approval Interface | Collect restaurant owner decisions |
| Logging Tool | Record approval, publishing, and error events |

## 7. Conditional Routing

LangGraph conditional edges determine the next node based on the current state.

### Route 1: Risk Evaluation

- Critical or High: Escalate to the restaurant owner.
- Medium, Low or Normal: Continue through the standard response workflow.

### Route 2: Response Validation

- Valid response: Continue to human approval.
- Invalid response: Regenerate or flag for manual handling.
- Repeated generation failure: Stop and record an error.

### Route 3: Human Approval

- Approve: Verify the approved text and proceed to publishing.
- Edit: Update the response and request approval again.
- Reject: Record rejection and stop publishing.

### Route 4: Publishing

- Success: Save publishing event and analytics.
- Failure: Record error and retry within the configured retry limit.
- Retry limit reached: Mark publishing as failed and notify the owner.

## 8. Human-in-the-Loop Approval Points

Human approval is a mandatory safety mechanism.

The owner can:

1. Review AI-generated responses.
2. Edit responses.
3. Regenerate responses.
4. Approve responses.
5. Reject responses.
6. Review escalated complaints.

**Important approval rules:**

- Critical and High-risk complaints must remain Pending until human review.
- No response can be published without explicit approval.
- Editing a previously approved response invalidates the previous approval.
- The exact approved text must be the text published.
- Rejected responses must never be published.

LangGraph's interrupt and resume mechanism can be used to pause execution while waiting for the owner's decision.

## 9. Data Flow

The architecture uses the eight datasets defined in the project:

| Dataset | Purpose |
|---|---|
| restaurants.json | Restaurant information |
| locations.json | Restaurant location information |
| reviews.json | Customer reviews |
| review_analysis.json | Sentiment and risk analysis |
| brand_guidelines.json | Restaurant-specific communication guidelines |
| response_drafts.json | Generated response drafts |
| approval_events.json | Human approval history |
| publishing_events.json | Publishing history |

These datasets support the complete workflow from review ingestion to publishing and analytics.

## 10. Error Handling

The agent must handle failures without publishing unsafe or unapproved responses.

Examples:

- Google API failure: Log the error and retry where appropriate.
- LLM failure: Use a safe fallback or stop for manual handling.
- RAG retrieval failure: Do not invent restaurant-specific policies.
- Invalid response: Regenerate or request manual intervention.
- Approval timeout: Keep the response Pending.
- Publishing failure: Record the failure and retry within limits.

All errors should be logged for monitoring and debugging.

## 11. Security and Safety

- Keep API keys in environment variables.
- Never expose credentials in logs.
- Validate external review data.
- Treat customer review text as untrusted input.
- Protect against prompt injection.
- Maintain restaurant-level data isolation.
- Require human approval before public publishing.
- Maintain an audit trail of approval and publishing events.

## 12. Future Implementation Plan

The architecture will be implemented incrementally.

1. Define the LangGraph state using TypedDict.
2. Implement review ingestion and validation nodes.
3. Implement sentiment and risk analysis.
4. Integrate RAG for brand guideline retrieval.
5. Integrate the LLM response-generation node.
6. Implement conditional routing.
7. Add human approval using LangGraph interrupts.
8. Implement approved-only publishing.
9. Add error handling and workflow testing.

---

## Conclusion

This design defines the proposed LangGraph architecture for the Google Review Response Agent.

It separates review analysis, risk detection, response generation, human approval, and publishing into manageable workflow nodes.

The architecture prioritizes customer safety, restaurant brand consistency, and human control over public responses.

**Project Principle: AI drafts. Humans decide.**