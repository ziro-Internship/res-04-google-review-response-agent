# RES-04 · Google Review Response Agent

> An AI-powered agent that helps restaurant and café owners manage Google reviews by generating personalized, brand-aligned responses and escalating critical customer complaints for human review.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

---

## Who Uses It

The primary users are:

- **Restaurant Owners:** Who want to maintain their online reputation without spending hours responding to reviews.
- **Café Owners:** Who need consistent and personalized communication with customers.
- **Restaurant Managers:** Who monitor customer feedback and handle complaints.

### Problem

Restaurant owners receive Google reviews regularly but often lack the time to respond to every review.

Manually writing responses creates several challenges:

- Delayed or unanswered customer reviews.
- Generic copy-paste responses that damage customer trust.
- Difficulty identifying serious complaints quickly.
- Inconsistent communication and brand voice.
- Time spent managing repetitive customer feedback.

The agent addresses these problems through AI-powered review analysis, response generation, and human approval.

---

## What It Does

- **Fetches Google Reviews:** Retrieves customer reviews from connected Google Business Profile locations.
- **Classifies Reviews:** Categorizes reviews as Positive, Neutral, Negative, or Critical Complaint.
- **Analyzes Sentiment:** Determines the sentiment and severity of customer feedback.
- **Retrieves Brand Guidelines:** Uses RAG to retrieve restaurant-specific tone, personality, and response guidelines.
- **Generates Personalized Replies:** Creates unique, professional responses based on the actual review.
- **Detects Critical Complaints:** Flags issues involving food safety, hygiene, poor service, staff behavior, and refund requests.
- **Human-in-the-Loop Approval:** Allows restaurant owners to review, edit, regenerate, approve, or reject responses.
- **Publishes Approved Replies:** Posts the exact approved response to Google Business Profile.
- **Tracks Analytics:** Monitors review trends, response activity, escalations, and approval statistics.

---

## How It Works

The agent follows a structured workflow:

```text
Google Business Profile
          |
          v
     Fetch Reviews
          |
          v
   Review Classification
          |
          v
   Sentiment & Risk Analysis
          |
          v
 Retrieve Brand Guidelines
          |
          v
   Generate AI Response
          |
          v
     Risk Evaluation
          |
          v
   Human Approval Required
          |
     +----+----+
     |         |
   Reject    Approve
     |         |
     v         v
  Stop /    Publish Reply
  Revise        |
                v
          Save Analytics
                |
                v
               END
```

### Agent Workflow

1. Fetch new reviews from Google Business Profile.
2. Classify each review and analyze sentiment.
3. Retrieve relevant brand guidelines using RAG.
4. Generate a personalized response using an LLM.
5. Evaluate the response and customer complaint severity.
6. Present the response to the restaurant owner.
7. Wait for explicit human approval.
8. Publish the approved response.
9. Store review information, response history, and analytics.

**Important:** The agent never publishes a public response without explicit human approval.

---

## Technology Stack

| Component            | Technology                  |
| -------------------- | --------------------------- |
| Programming Language | Python                      |
| Agent Orchestration  | LangGraph                   |
| LLM Integration      | OpenAI / Groq               |
| LLM Framework        | LangChain                   |
| Backend API          | FastAPI                     |
| Frontend Dashboard   | Streamlit                   |
| RAG                  | FAISS                       |
| Embeddings           | Sentence Transformers       |
| Database             | SQLite / PostgreSQL         |
| External Integration | Google Business Profile API |
| Deployment           | Docker                      |

---

## RAG Architecture

The agent uses Retrieval-Augmented Generation (RAG) to generate responses that match each restaurant's communication style.

### Knowledge Sources

Restaurant-specific documents can contain:

- Brand personality and tone.
- Customer communication guidelines.
- Preferred greetings and closing statements.
- Phrases to avoid.
- Complaint-handling policies.
- Escalation guidelines.

### RAG Workflow

```text
Brand Documents
       |
       v
 Document Loading
       |
       v
 Text Chunking
       |
       v
 Embedding Generation
       |
       v
 FAISS Vector Store
       |
       v
 Retrieve Relevant Guidelines
       |
       v
 LLM Response Generation
```

---

## Human-in-the-Loop

Human approval is a mandatory part of the system.

Restaurant owners can:

- Review AI-generated responses.
- Edit responses before publishing.
- Regenerate responses.
- Approve responses.
- Reject responses.
- Review escalated complaints.

If an owner edits a response, the edited version must be approved before publication. Approval of an earlier draft does not authorize publishing a modified response.

Critical complaints require special attention and escalation.

---

## Project Structure

```text
google-review-response-agent/
│
├── app/
│   ├── api.py
│   ├── config.py
│   ├── db.py
│   ├── models.py
│   ├── graph.py
│   ├── llm.py
│   ├── rag.py
│   ├── gbp.py
│   └── prompts.py
│
├── brand_docs/
│   └── brand_voice.md
│
├── tests/
│   └── test_risk.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

*The structure will evolve as implementation progresses.*

---

## Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ziro-Internship/res-04-google-review-response-agent.git
cd res-04-google-review-response-agent
```

### 2. Create a Virtual Environment

**Windows:**

```cmd
python -m venv .venv
.venv\Scripts\activate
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

Copy the example configuration:

**Windows:**

```cmd
copy .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Configure the required model provider and API credentials in `.env`.

Never commit `.env` or expose API keys.

### 5. Run the Application

Start the FastAPI backend:

```bash
uvicorn app.api:app --reload
```

Run the Streamlit dashboard:

```bash
streamlit run app/dashboard.py
```

*Run commands may be updated as the implementation evolves.*

---

## Testing

Run the test suite:

```bash
pytest -q
```

Testing will cover:

- Review classification.
- Sentiment analysis.
- Critical complaint detection.
- Brand guideline retrieval.
- Response generation.
- Human approval workflow.
- Publishing safeguards.

---

## Analytics

The dashboard will provide insights into:

| Metric              | Description                                 |
| ------------------- | ------------------------------------------- |
| Reviews Processed   | Total number of reviews analyzed            |
| Positive Reviews    | Number of positive customer reviews         |
| Negative Reviews    | Number of negative customer reviews         |
| Critical Complaints | Number of escalated complaints              |
| Response Time       | Time taken to prepare and approve responses |
| Approval Rate       | Percentage of AI drafts approved by owners  |

---

## Security and Reliability

The system is designed around the following principles:

- Secure API key and credential management.
- Google OAuth authentication for authorized Business Profile access.
- Restaurant-level data isolation.
- Human approval before public actions.
- Audit logs for approval and publishing activities.
- Error handling and retry mechanisms.
- Protection against prompt injection in customer review text.
- No unnecessary exposure of customer information.

---

## Development Roadmap

| Day            | Milestone                                          |
| -------------- | -------------------------------------------------- |
| Day 1          | Kickoff, repository setup, Python environment      |
| Day 2          | Problem definition and user requirements           |
| Day 3          | Database schema and data model                     |
| Day 4          | Synthetic review data generation                   |
| Day 5          | Agent architecture and workflow design             |
| Day 6–7        | Tools and tool testing                             |
| Day 8          | LLM integration and prompt engineering             |
| Day 9–11       | LangGraph agent implementation                     |
| Day 12         | FastAPI integration                                |
| Day 13         | Human approval workflow                            |
| Day 14–15      | Evaluation and testing                             |
| Day 16         | Docker and deployment                              |
| Day 17         | Client adoption configuration                      |
| Remaining days | Integration, improvements, and final demonstration |

---

## Current Development Status

**Project:** RES-04 — Google Review Response Agent

**Current Phase:** Day 1 — Kickoff

**Status:**

- [x] Repository identified.
- [x] Initial README reviewed.
- [ ] Python environment setup verified.
- [ ] Dependencies installed and tested.
- [ ] First personal setup commit submitted.

---

## Project Principle

**AI drafts. Humans decide.**

The purpose of this agent is not to replace restaurant owners. It is to reduce repetitive work, improve customer communication, and help owners respond to reviews more effectively while keeping them in control of every public response.
