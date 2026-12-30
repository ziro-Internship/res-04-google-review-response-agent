# ReviewAssist — Client Adoption Kit

## 1. Overview

ReviewAssist is an AI-assisted review management application for restaurants and cafés.

It helps business teams:
- View and manage customer reviews.
- Analyze review sentiment and risk.
- Generate responses using business-specific brand guidelines.
- Escalate sensitive complaints for human attention.
- Require human approval before protected actions.

The application uses a configurable client profile so the same application can be adapted to different businesses without changing its core application code.

## 2. Client configuration

The active client is configured in `config/client.yaml`.

Example:

```yaml
client_name: Deccan Spice House
restaurant_id: REST001
business_type: Restaurant
city: Hyderabad
language: en
timezone: Asia/Kolkata
contact_hours: "09:00-21:00"
currency: INR

needs_approval:
  - send_message
  - record_payment
  - send_appointment_confirmation
  - send_appointment_reminder
```

Configuration fields:

| Field | Purpose |
|---|---|
| client_name | Business display name |
| restaurant_id | Unique ID matching the restaurant data |
| business_type | Restaurant, cafe, or another supported business type |
| city | Business location |
| language | Preferred response language |
| timezone | Business timezone |
| contact_hours | Business contact hours |
| currency | Business currency |
| needs_approval | Actions requiring human approval |

The application validates required configuration fields and checks that the configured restaurant ID exists in `data/generated/restaurants.json`.

## 3. Setup instructions

### Requirements

- Python 3.13
- Git
- Docker Desktop (for Docker deployment)
- A configured model provider and API key for AI features

### Local setup

1. Clone the repository:

   ```bash
   git clone https://github.com/ziro-Internship/res-04-google-review-response-agent.git
   cd res-04-google-review-response-agent
   ```

2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure the environment variables in `.env`. Keep API keys private and never commit the file.

5. Update `config/client.yaml` with the client's details.

6. Start the application using the local development commands documented in the project README.

## 4. Docker deployment

The application provides a Docker Compose configuration for the API and dashboard.

Start both services:

```bash
docker compose -f docker-compose.reviewassist.yml up --build
```

Expected local endpoints:

- Streamlit dashboard: `http://localhost:8501`
- FastAPI backend: `http://localhost:8000`
- API health check: `http://localhost:8000/health`

Stop the services:

```bash
docker compose -f docker-compose.reviewassist.yml down
```

## 5. Data onboarding

Before onboarding a real business:

1. Obtain authorization to process its review data.
2. Prepare the data using the formats described in `DATA_SCHEMA.md`.
3. Map the business to a unique restaurant ID.
4. Add the corresponding business record to the restaurant data.
5. Import authorized review data and relevant brand guidelines.
6. Validate the client configuration.
7. Test sentiment analysis, response generation, escalation, and approval workflows.

The current demonstration uses synthetic review data. Production data ingestion and integrations must be configured separately.

## 6. Second-client swap test

The same application can be configured for a second business by changing the client configuration.

### Client A — Deccan Spice House

```yaml
client_name: Deccan Spice House
restaurant_id: REST001
business_type: Restaurant
city: Hyderabad
language: en
timezone: Asia/Kolkata
contact_hours: "09:00-21:00"
currency: INR
needs_approval:
  - send_message
  - record_payment
  - send_appointment_confirmation
  - send_appointment_reminder
```

### Client B — Urban Bites Cafe

```yaml
client_name: Urban Bites Cafe
restaurant_id: REST002
business_type: Cafe
city: Bengaluru
language: en
timezone: Asia/Kolkata
contact_hours: "09:00-21:00"
currency: INR
needs_approval:
  - send_message
  - record_payment
  - send_appointment_confirmation
  - send_appointment_reminder
```

### Swap procedure

1. Back up the current `config/client.yaml`.
2. Replace its values with Client B's configuration.
3. Verify that `REST002` exists in `data/generated/restaurants.json`.
4. Run:

   ```bash
   python -c "from app.client_config import load_client_config; c=load_client_config(); print(c['client_name'], c['restaurant_id'], c['city'])"
   ```

5. Restart the application so the new configuration is loaded.
6. Confirm that Urban Bites Cafe is selected by default.
7. Verify that the dashboard displays the second client's review workspace.

Expected configuration output:

```text
Urban Bites Cafe REST002 Bengaluru
```

No application source-code changes should be needed for this configuration swap.

## 7. Security and human approval

- Keep model-provider API keys and credentials in environment variables.
- Do not commit `.env` files or customer secrets.
- Process only business data the client is authorized to provide.
- Require human approval for protected actions.
- Escalate serious complaints, including food-safety and hygiene concerns.
- Review privacy, retention, and access-control requirements before production deployment.

## 8. Current demo scope and production limitations

The current ReviewAssist demonstration uses synthetic review data and a mock review-management workflow.

It demonstrates review analysis, brand-guideline-based response drafting, escalation, and human approval.

The current demo does not claim to:
- Fetch live Google Business Profile reviews.
- Publish responses directly to Google.
- Provide a live WhatsApp or Telegram integration.

A production rollout would require authorized data ingestion, real channel integrations, secure credential management, persistent production storage, and appropriate operational and privacy checks.

## 9. Adoption checklist

- [ ] Client details entered in `config/client.yaml`.
- [ ] Restaurant ID verified against restaurant data.
- [ ] Required dependencies installed.
- [ ] Environment variables configured securely.
- [ ] Authorized business data prepared.
- [ ] Brand guidelines reviewed.
- [ ] Review analysis tested.
- [ ] Sensitive-review escalation tested.
- [ ] Human approval workflow tested.
- [ ] Second-client configuration swap completed.

---

**ReviewAssist — Google Review Response Agent**

AI drafts. Humans decide.