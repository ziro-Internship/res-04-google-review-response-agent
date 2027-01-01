# ReviewAssist — Google Review Response Agent

> **AI drafts. Humans decide.**

ReviewAssist is an AI-powered review management assistant that helps restaurant and café owners understand customer feedback, analyze sentiment, identify serious complaints, and generate personalized responses using restaurant-specific brand guidelines.

Built as part of the **Ziro.digital 20-Day Agent Internship — RES-04**.

**Demo:** [Add demo video link]

**Repository:** https://github.com/ziro-Internship/res-04-google-review-response-agent

---

## 1. Project Overview

Restaurants receive customer feedback regularly, but responding to every review manually can be time-consuming.

ReviewAssist helps restaurant managers streamline this process through AI-powered review analysis and response generation while keeping humans in control of sensitive decisions.

### Key objectives

- Understand customer feedback.
- Identify positive, neutral, and negative sentiment.
- Detect serious complaints involving food safety and hygiene.
- Retrieve restaurant-specific brand guidelines.
- Generate personalized response drafts.
- Require human approval for sensitive actions.
- Provide a centralized review management dashboard.

## 2. Features

### Review Management
- Browse synthetic customer reviews.
- Filter reviews by restaurant and star rating.
- Search reviewer names and review text.
- Select individual reviews for analysis.

### AI-Powered Analysis
- Sentiment classification.
- Risk-level assessment.
- Serious complaint detection.
- Explanation of the analysis.

### AI Response Generation
- Generate personalized customer responses.
- Retrieve restaurant-specific brand guidelines.
- Use review context to produce relevant drafts.
- Avoid generic, repetitive responses.

### Human-in-the-Loop Approval
- Require approval for sensitive actions.
- Support approval and rejection workflows.
- Escalate serious food-safety and hygiene complaints.
- Prevent unapproved actions from proceeding.

### Multi-Client Configuration
- Configure restaurant identity.
- Select restaurant-specific guidelines.
- Support different restaurant configurations.
- Validate client configuration during application startup.

### Restaurant Search
- Search restaurants using restaurant names and location-related queries.
- Display matching restaurant information.

### Dashboard
- Review statistics.
- Rating distribution.
- Customer review queue.
- AI analysis results.
- Response drafts.
- Restaurant selection and configuration.

## 3. Application Architecture

```mermaid
flowchart TD
    A[Restaurant Owner / Manager] --> B[Streamlit Dashboard]

    B --> C[FastAPI Backend]

    C --> D[LangGraph Agent]

    D --> E[Review Analysis]
    D --> F[RAG Guideline Retrieval]
    D --> G[Human Approval Workflow]

    E --> H[LLM Integration]
    F --> I[Restaurant Brand Guidelines]

    J[Synthetic Review Dataset] --> E
    K[Client Configuration] --> D

    H --> L[AI Response Draft]
    I --> L

    L --> G

    G -->|Approved| M[Mock Approved Action]
    G -->|Rejected| N[Action Rejected]

    M --> O[Workflow Result]
    N --> O

    O --> B
```

### Main components

| Component | Responsibility |
|---|---|
| Streamlit | User interface and review dashboard |
| FastAPI | Backend API |
| LangGraph | Agent workflow orchestration |
| LangChain | LLM integration |
| Groq | LLM provider |
| RAG | Restaurant-specific guideline retrieval |
| JSON | Synthetic review and generated data |
| YAML | Client configuration |
| Docker | Containerization |
| Pytest | Automated testing |

## 4. Technology Stack

- **Language:** Python
- **Frontend:** Streamlit
- **Backend:** FastAPI
- **Agent Framework:** LangGraph
- **LLM Framework:** LangChain
- **LLM Provider:** Groq
- **Knowledge Retrieval:** Custom RAG retriever
- **Configuration:** YAML
- **Data Storage:** JSON-based synthetic demonstration data
- **Testing:** Pytest
- **Deployment:** Docker

## 5. Project Structure

```text
res-04-google-review-response-agent/
│
├── app/
│   ├── api.py
│   ├── dashboard.py
│   ├── graph.py
│   ├── state.py
│   ├── llm.py
│   ├── auth.py
│   ├── client_config.py
│   │
│   ├── reviews/
│   │   ├── dashboard.py
│   │   └── repository.py
│   │
│   ├── rag/
│   │   └── retriever.py
│   │
│   ├── ui/
│   │   └── landing.py
│   │
│   └── structured_output.py
│
├── config/
│   └── client.yaml
│
├── data/
│   ├── reviews_mock.json
│   └── generated/
│       ├── restaurants.json
│       ├── brand_guidelines.json
│       ├── review_analysis.json
│       └── ...
│
├── evals/
│   └── run_evals.py
│
├── tests/
│
├── scripts/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── ADOPTION.md
└── README.md
```

## 6. Installation and Setup

### Prerequisites

- Python 3.11 or newer
- Git
- pip
- Groq API key
- Docker (optional)

### Step 1: Clone the repository

```bash
git clone https://github.com/ziro-Internship/res-04-google-review-response-agent.git

cd res-04-google-review-response-agent
```

### Step 2: Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Configure environment variables

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Add your required model provider credentials to `.env`.

Never commit API keys or expose secrets in public repositories.

### Step 5: Start the FastAPI backend

Open the first PowerShell terminal:

```powershell
uvicorn app.api:app --reload --host 127.0.0.1 --port 8000
```

Check backend health:

```text
http://127.0.0.1:8000/health
```

### Step 6: Start the Streamlit dashboard

Open a second PowerShell terminal:

```powershell
.venv\Scripts\Activate.ps1

streamlit run app/dashboard.py
```

Open the local dashboard URL shown in the terminal, usually:

```text
http://localhost:8501
```

## 7. Client Configuration

ReviewAssist supports restaurant-specific configuration through:

```text
config/client.yaml
```

The configuration includes:

- Client name.
- Restaurant ID.
- Business type.
- City.
- Language.
- Timezone.
- Contact hours.
- Currency.
- Actions requiring approval.

The application validates the configuration and checks that the configured restaurant exists in the restaurant dataset.

See [ADOPTION.md](ADOPTION.md) for client onboarding and configuration details.

## 8. Review Analysis and RAG

ReviewAssist retrieves relevant restaurant-specific guidelines before generating a response.

### Guideline information

- Restaurant communication tone.
- Preferred response style.
- Customer acknowledgement rules.
- Privacy restrictions.
- Compensation and refund restrictions.
- Escalation rules.

### Workflow

1. Select a customer review.
2. Retrieve the relevant restaurant guidelines.
3. Analyze sentiment and risk.
4. Generate a personalized response draft.
5. Present the result for human review.

## 9. Human Approval and Safety

Human oversight is a core design principle.

The system requires approval for configured sensitive actions.

Serious food-safety and hygiene complaints are escalated for management attention.

The workflow supports rejection as well as approval.

**ReviewAssist does not automatically publish responses to Google Business Profile.** The current project uses synthetic demonstration data and mock workflows.

## 10. Running Tests and Evaluations

Run the automated test suite:

```powershell
pytest -q
```

Run the agent evaluation:

```powershell
python evals\run_evals.py
```

The tests and evaluations cover areas such as:

- Review repository and filtering.
- Restaurant configuration.
- Structured review analysis.
- RAG guideline retrieval.
- Agent workflow.
- Human approval.
- API behavior.
- Safety and evaluation scenarios.

**Last recorded verification:** 82 automated tests passed and 24/24 evaluation cases passed. Run the commands above to verify the current checkout.

## 11. Demo Workflow

The five-minute demonstration covers:

1. Introduction to ReviewAssist.
2. Login and restaurant dashboard.
3. Customer review queue and search.
4. Sentiment and risk analysis.
5. AI response generation.
6. Human approval and rejection.
7. Restaurant search.
8. Architecture and project conclusion.

**Demo video:** [Add your recorded video link]

## 12. Limitations and Future Improvements

### Current limitations

- Uses synthetic customer review data.
- Does not fetch live Google Business Profile reviews.
- Does not publish responses to Google.
- Uses demonstration workflows for approval and publishing-related actions.

### Future improvements

- Authorized Google Business Profile integration.
- Persistent production database.
- Advanced review analytics.
- More sophisticated multilingual responses.
- Production authentication and authorization.
- Monitoring and audit reporting.

## 13. Development Milestones

| Day | Milestone |
|---|---|
| 1–2 | Project kickoff and requirements |
| 3–4 | Data models and synthetic data |
| 5 | Architecture and design |
| 6–7 | Tools and testing |
| 8 | Structured LLM output |
| 9–11 | LangGraph, RAG and approval workflow |
| 12 | FastAPI and Streamlit integration |
| 13–15 | Workflow improvements and evaluation |
| 16 | Docker and deployment |
| 17 | Multi-client adoption configuration |
| 18 | Demo and documentation |

## 14. Project Principle

**AI drafts. Humans decide.**

ReviewAssist is designed to reduce repetitive review-management work while helping restaurant owners maintain consistent customer communication.

AI assists with understanding feedback and preparing responses, but humans remain responsible for sensitive decisions.

---

**Project:** RES-04 — Google Review Response Agent
