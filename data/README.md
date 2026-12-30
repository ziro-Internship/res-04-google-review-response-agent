# ReviewAssist — Google Review Response Agent

> **AI drafts. Humans decide.**

ReviewAssist is an AI-powered review management assistant designed for restaurant and café owners. It analyzes customer reviews, identifies sentiment and potential risks, retrieves restaurant-specific brand guidelines, and generates personalized response drafts.

Human managers remain in control: sensitive responses require explicit approval before any publishing action.

Built as part of the **Ziro.digital 20-Day Agent Internship — RES-04**.

---

## Overview

Restaurants receive customer feedback every day, but responding to every review takes time and effort.

ReviewAssist helps restaurant managers:

- Understand customer feedback quickly.
- Identify positive, negative, and critical reviews.
- Detect food-safety and hygiene-related complaints.
- Generate personalized, brand-aligned response drafts.
- Review and approve AI-generated responses.
- Maintain control over sensitive customer interactions.

## Key Features

| Feature | Description |
|---|---|
| Review Management | Load and manage synthetic restaurant reviews. |
| Sentiment Analysis | Classify reviews as positive, neutral, or negative. |
| Risk Detection | Identify low, medium, high, and critical-risk complaints. |
| RAG-Based Guidelines | Retrieve restaurant-specific brand instructions. |
| AI Response Generation | Generate contextual and personalized response drafts. |
| Human Approval | Require human approval for sensitive actions. |
| Safety Guardrails | Escalate food-safety and hygiene complaints. |
| Restaurant Search | Search available restaurant workspaces. |
| Dashboard | Manage reviews and interact with the ReviewAssist agent. |
| FastAPI Backend | Provide API endpoints for dashboard and agent communication. |

## Application Workflow

```text
       Synthetic Reviews
               |
               v
        Review Processing
               |
               v
       Sentiment Analysis
               |
               v
          Risk Detection
               |
               v
      Retrieve Brand Guidelines
               |
               v
       AI Response Generation
               |
               v
        Approval Evaluation
               |
          +----+----+
          |         |
       Approval   Rejection
          |         |
          v         v
       Approved   Revise Draft
          |
          v
    Mock Publishing Workflow
```

**Core principle:** No sensitive public-facing action should occur without explicit human approval.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| LLM Providers | Groq / OpenAI-compatible providers |
| Backend | FastAPI |
| Frontend | Streamlit |
| Structured Output | Pydantic |
| Retrieval | JSON-based brand guideline retrieval |
| Data | Synthetic JSON datasets |
| Containerization | Docker |
| Deployment Preparation | Render |

## Project Architecture

```text
res-04-google-review-response-agent/
│
├── app/
│   ├── api.py
│   ├── auth.py
│   ├── dashboard.py
│   ├── graph.py
│   ├── llm.py
│   ├── structured_output.py
│   │
│   ├── reviews/
│   │   └── repository.py
│   │
│   ├── rag/
│   │   └── retriever.py
│   │
│   ├── schemas/
│   ├── prompts/
│   ├── tools/
│   └── ui/
│
├── data/
│   ├── reviews_mock.json
│   └── generated/
│       ├── restaurants.json
│       └── brand_guidelines.json
│
├── evals/
├── tests/
├── scripts/
│
├── .env.example
├── .gitignore
├── .dockerignore
├── requirements.txt
├── Dockerfile
├── docker-compose.reviewassist.yml
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/ziro-Internship/res-04-google-review-response-agent.git

cd res-04-google-review-response-agent
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required model provider in `.env`.

Example:

```env
LLM_MODEL=groq:openai/gpt-oss-20b
GROQ_API_KEY=your_groq_api_key
```

Other supported configuration variables include:

- `OPENAI_API_KEY`
- `GOOGLE_API_KEY`
- `REVIEWASSIST_AUTH_EMAIL`
- `REVIEWASSIST_AUTH_PASSWORD_HASH`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`

API keys and secrets must never be committed to GitHub.

Without an LLM configuration, the application can run in offline rule-based mode.

## Running the Application

### Option 1: Run Locally

Start the FastAPI backend:

```powershell
uvicorn app.api:app --reload --host 127.0.0.1 --port 8000
```

Start the Streamlit dashboard in another terminal:

```powershell
streamlit run app/dashboard.py
```

Open:

- Dashboard: http://localhost:8501
- API documentation: http://localhost:8000/docs
- API health: http://localhost:8000/health

### Option 2: Run Using Docker

Build and start both services:

```powershell
docker compose -f docker-compose.reviewassist.yml up --build -d
```

Check running containers:

```powershell
docker compose -f docker-compose.reviewassist.yml ps
```

View logs:

```powershell
docker compose -f docker-compose.reviewassist.yml logs -f
```

Stop services:

```powershell
docker compose -f docker-compose.reviewassist.yml down
```

Docker services:

| Service | Port |
|---|---|
| FastAPI Agent | 8000 |
| Streamlit Dashboard | 8501 |

Open the dashboard at http://localhost:8501.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend availability |
| POST | `/chat` | Interact with the agent |
| POST | `/approve` | Handle approval actions |
| POST | `/login` | Demo authentication |

Interactive API documentation:

```text
http://localhost:8000/docs
```

## Safety and Human Approval

ReviewAssist is designed with human oversight.

- Sensitive actions require explicit approval.
- Food-safety complaints receive critical-risk handling.
- Hygiene-related complaints are escalated.
- AI-generated drafts should not make unsupported promises.
- Customer review text is treated as untrusted input.
- The application must not claim that a response was published unless the publishing operation actually succeeded.

## Testing

Run all tests:

```powershell
pytest -q
```

Run evaluation scenarios:

```powershell
python evals/run_evals.py
```

Tests cover review processing, restaurant lookup, structured analysis, guideline retrieval, API behavior, and approval safeguards.

## Deployment

The application is packaged using Docker.

The deployment target is **Render**, with separate web services planned for:

1. FastAPI backend.
2. Streamlit dashboard.

Render environment variables will be configured through its dashboard. Secrets must not be stored in the repository.

**Deployment status:** Preparation in progress. A public production URL will be added after successful deployment and verification.

## Dataset

The project uses synthetic review data for development and demonstration.

The dataset includes:

- Restaurant information.
- Customer review text.
- Ratings and review dates.
- Review analysis.
- Brand guidelines.
- Draft responses.
- Approval and publishing-event records.

Live Google Business Profile integration is not currently claimed as an implemented feature.

## Development Roadmap

| Phase | Work |
|---|---|
| Days 1–5 | Project setup, data modeling, architecture |
| Days 6–8 | Tools, LLM integration, structured output |
| Days 9–11 | LangGraph, RAG, approval and safety |
| Day 12 | FastAPI and Streamlit integration |
| Days 13–15 | Human approval, evaluations and improvements |
| Day 16 | Docker packaging and deployment |
| Days 17–20 | Client configuration, integration and final demonstration |

## Project Information

**Project:** RES-04 — Google Review Response Agent
**Organization:** Ziro.digital
**Internship:** 20-Day Agent Internship
**Application:** ReviewAssist

---

## Project Principle

**AI drafts. Humans decide.**

ReviewAssist aims to reduce repetitive review-management work, improve customer communication, and help restaurant owners manage their online reputation while retaining control over every important response.