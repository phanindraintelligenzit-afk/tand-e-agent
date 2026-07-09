# Getting Started with the T&E Agent

> **Est. time:** 10 minutes  
> **Prerequisites:** Docker & Docker Compose, Python 3.12+

This guide walks you through setting up the T&E Agent on your local machine and submitting your first expense.

---

## Step 1: Clone & Configure

```bash
git clone https://github.com/phanindraintelligenzit-afk/tand-e-agent.git
cd tand-e-agent

# Copy the environment template
cp .env.example .env
```

Open `.env` and customize the following (or keep defaults for local dev):

```env
# Change in production!
JWT_SECRET_KEY=your-secret-key-here

# Database
DB_NAME=tand_e_agent
DB_USER=postgres
DB_PASSWORD=postgres

# Storage
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
```

---

## Step 2: Start All Services

```bash
docker compose -f deploy/docker-compose.yml up -d
```

Docker Compose starts 8 services. This takes 30–60 seconds on first run.

**Verify everything is running:**

```bash
docker compose -f deploy/docker-compose.yml ps
```

All services should show `Up` status.

---

## Step 3: Verify Health

Check the API health endpoint:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

---

## Step 4: Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane@example.com",
    "password": "securePass123!",
    "full_name": "Jane Doe",
    "department": "Engineering",
    "role": "employee",
    "level": 3
  }'
```

Save the returned `id` — you'll use it for logins and WebSocket connections.

---

## Step 5: Login & Get a Token

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "jane@example.com", "password": "securePass123!"}' \
  | jq .
```

Save the `access_token` from the response. Export it for convenience:

```bash
export TOKEN="eyJhbGciOiJIUzI1NiIs..."
```

---

## Step 6: Submit Your First Expense

```bash
curl -X POST http://localhost:8000/api/v1/expenses \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "amount": 45.50,
    "currency": "USD",
    "category": "meals",
    "merchant": "WeWork Cafe",
    "description": "Team lunch",
    "date": "2026-07-09"
  }' | jq .
```

Expected response (status `pending_policy_check`):
```json
{
  "id": "uuid",
  "status": "pending_policy_check",
  "amount": 45.50,
  "currency": "USD",
  "category": "meals",
  "merchant": "WeWork Cafe",
  "expense_date": "2026-07-09",
  "created_by": "uuid",
  "created_at": "2026-07-09T12:00:00Z",
  "updated_at": "2026-07-09T12:00:00Z"
}
```

The Expense Agent receives the `expense.created` event and triggers the policy check automatically.

---

## Step 7: Check Your Expense Status

```bash
curl http://localhost:8000/api/v1/expenses \
  -H "Authorization: Bearer $TOKEN" | jq .
```

Review the `status` field — it transitions through `pending_policy_check` → `pending_approval` → `approved` (or `rejected`).

---

## Step 8: Upload a Receipt

```bash
curl -X POST http://localhost:8000/api/v1/receipts/scan \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/receipt.jpg" | jq .
```

```json
{
  "receipt_id": "uuid",
  "status": "processing",
  "estimated_seconds": 5,
  "poll_url": "/api/v1/receipts/{receipt_id}/status"
}
```

---

## Step 9: Access the Streamlit UI

Open http://localhost:8501 in your browser.

The Streamlit frontend provides a dashboard for:
- Viewing and filtering expenses
- Uploading receipts
- Checking reimbursement status
- Monitoring policy violations

![Streamlit UI](https://via.placeholder.com/800x450?text=T%26E+Agent+Dashboard)

---

## Step 10: Try the Dry-Run Policy Validator

Create a policy that flags meals over $75:

```bash
# First, re-login as finance_admin to create policies
# (or register a new user with role "finance_admin")

curl -X POST http://localhost:8000/api/v1/policies \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "name": "Meal Cap",
    "description": "Maximum $75 per meal",
    "policy_type": "spending_limit",
    "scope": "per_expense",
    "conditions": {"max_amount": 75.00, "categories": ["meals"]},
    "action": "flag_for_approval",
    "priority": 100,
    "enabled": true
  }'
```

Then validate an expense against it:

```bash
curl -X POST http://localhost:8000/api/v1/policies/validate \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "amount": 150.00,
    "category": "meals",
    "merchant": "Fancy Restaurant",
    "date": "2026-07-09"
  }' | jq .
```

---

## Monitoring Services

| Service | URL | Purpose |
|---------|-----|---------|
| Streamlit UI | http://localhost:8501 | Employee dashboard |
| Swagger Docs | http://localhost:8000/docs | Interactive API explorer |
| API Health | http://localhost:8000/health | Backend status |
| MinIO Console | http://localhost:9001 | Object storage admin |
| Flower | http://localhost:5555 | Celery task monitoring |

---

## Troubleshooting

| Problem | Check |
|---------|-------|
| `docker compose` fails | Docker Desktop installed? Ports 5432/6379/8000 free? |
| API returns 401 | Token expired? Run `POST /auth/refresh` or re-login |
| Expenses not progressing through statuses | Redis running? Celery worker started? |
| Receipt upload fails | MinIO running? Check http://localhost:9001 |
| Can't connect to Streamlit UI | Frontend container started? Check `docker compose ps` |

---

## Next Steps

- ▶️ Read the [API Reference](../api.md) for the full endpoint catalog
- 🧠 Understand the [Expense Workflow](expense-workflow.md) — how expenses flow through the 5 agents
- 🏗️ Dive into the [Architecture Overview](../architecture.md)
- 🔒 Review the [Security Guide](../security.md)
- 🚢 Learn about [Deployment](../deployment.md) options