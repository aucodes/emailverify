# Email Verify API

FastAPI proof-of-concept that wraps Azure Communication Services to send
templated notification emails for access requests.

## Structure

- `api/main.py` – FastAPI application factory
- `api/config.py` – Pydantic settings pulled from env/.env
- `api/libs/email/` – Email module (service + templates)
- `api/routers/` – Health + email endpoints

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Provide environment variables (or create `.env`):

   ```text
   AZURE_COMMUNICATION_CONNECTION_STRING="endpoint=..."
   EMAIL_SENDER_ADDRESS="DoNotReply@xxxx.azurecomm.net"
   SERVICE_BASE_URL="http://localhost:8000"
   DEFAULT_NOTIFICATION_RECIPIENTS='["approver@example.com"]'
   ```

## Run

```bash
uvicorn api.main:app --reload
```

## Endpoints

- `GET /health` – basic health check
- `POST /health/email` – smoke test that sends a templated email using
  the shared service (useful to verify Azure config).

Other routers in your application can inject `EmailService` via
`Depends(get_email_service)` and trigger the templates as needed.
