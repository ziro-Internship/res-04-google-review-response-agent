# ReviewAssist — System Architecture

## Overview

ReviewAssist is an AI-powered Google Review Response Agent built with Streamlit, FastAPI, LangGraph, LangChain and a restaurant-specific RAG workflow.

The system analyzes synthetic customer reviews, identifies sentiment and risk, generates personalized response drafts, and supports human approval for sensitive actions.

## Architecture Diagram

```mermaid
flowchart TD
    A["Restaurant Owner / Manager"] --> B["Streamlit Dashboard"]
    B --> C["FastAPI Backend"]
    C --> D["LangGraph Agent"]
    D --> E["Review Analysis"]
    D --> F["RAG Guideline Retrieval"]
    D --> G["Human Approval Workflow"]
    E --> H["LLM Integration"]
    F --> I["Restaurant Brand Guidelines"]
    J["Synthetic Review Dataset"] --> E
    K["Client Configuration"] --> D
    H --> L["AI Response Draft"]
    I --> L
    L --> G
    G -->|Approved| M["Mock Approved Action"]
    G -->|Rejected| N["Action Rejected"]
    M --> O["Workflow Result"]
    N --> O
    O --> B
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| Streamlit | Dashboard and user interface |
| FastAPI | Backend API endpoints |
| LangGraph | Agent workflow orchestration |
| LangChain | LLM integration |
| Groq | Language model provider |
| RAG | Restaurant-specific guideline retrieval |
| JSON | Synthetic review data |
| YAML | Client configuration |
| Human Approval | Approval and rejection of sensitive actions |

## Review Processing Workflow

1. Restaurant manager selects a customer review.
2. Review text is passed for analysis.
3. The system retrieves relevant restaurant guidelines.
4. The LLM analyzes sentiment and risk.
5. A personalized response draft is generated.
6. Sensitive actions are paused for human approval.
7. The owner approves or rejects the action.
8. The workflow returns the result to the dashboard.

## Safety and Human Oversight

- Serious food-safety and hygiene complaints require escalation.
- Sensitive actions require explicit approval.
- Rejected actions must not proceed.
- AI-generated responses are drafts until reviewed.
- The current demonstration uses synthetic reviews and mock workflows.

## Data and Integration Scope

The current demonstration uses local synthetic JSON review data and restaurant-specific configuration.

It does not fetch live Google Business Profile reviews or publish responses to Google.

## Deployment

The application supports Docker-based deployment with Streamlit as the frontend and FastAPI as the backend.

For local development:

**Backend**
```powershell
uvicorn app.api:app --reload --host 127.0.0.1 --port 8000
```

**Frontend**
```powershell
streamlit run app/dashboard.py
```