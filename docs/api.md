# API Reference

Base URL: `http://localhost:8000`  
API Prefix: `/api/v1`  
Auth: JWT Bearer Token (`Authorization: Bearer <token>`)  
Format: JSON

> Interactive Swagger docs available at http://localhost:8000/docs when running locally.

---

## Authentication

All endpoints except `/auth/register` and `/auth/login` require a valid JWT access token.

### Token Types

| Token | Lifetime | Usage |
|-------|----------|-------|
| Access Token | 15 minutes | All API requests via `Authorization: Bearer` header |
| Refresh Token | 7 days | Exchanged for a new access/refresh token pair |

### POST `/api/v1/auth/register`

Register a new user. Creates a default company if none exists.

**Request Body:**
```json
{
  "email": "user@company.com",
  "password": "securePass123!",
  "full_name": "Jane Doe",
  "department": "Engineering",
  "role": "employee",
  "level": 3
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "email": "user@company.com",
  "full_name": "Jane Doe",
  "department": "Engineering",
  "role": "employee",
  "level": 3,
  "is_active": true,
  "created_at": "2026-07-09T12:00:00Z"
}
```

**Errors:** `409 Conflict` — email already registered

---

### POST `/api/v1/auth/login`

Authenticate and receive JWT tokens.

**Request Body:**
```json
{
  "email": "user@company.com",
  "password": "securePass123!"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "user@company.com",
    "full_name": "Jane Doe",
    "role": "employee"
  }
}
```

**Errors:** `401 Unauthorized` — invalid credentials

---

### POST `/api/v1/auth/refresh`

Exchange a refresh token for a new token pair.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

---

## Expenses

### POST `/api/v1/expenses`

Create a new expense. Triggers async policy enforcement check.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`  
**Idempotent:** Yes (via `Idempotency-Key` header)

**Request Body:**
```json
{
  "amount": 145.50,
  "currency": "USD",
  "category": "meals",
  "merchant": "WeWork Cafe",
  "description": "Client lunch — Q3 planning",
  "date": "2026-07-08",
  "project_id": "uuid (optional)",
  "cost_center": "ENG-42 (optional)",
  "trip_id": "uuid (optional)",
  "receipt_id": "uuid (optional)"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "status": "pending_policy_check",
  "amount": 145.50,
  "currency": "USD",
  "category": "meals",
  "merchant": "WeWork Cafe",
  "expense_date": "2026-07-08",
  "created_by": "uuid",
  "created_at": "2026-07-09T12:00:00Z",
  "updated_at": "2026-07-09T12:00:00Z"
}
```

**Expense Status Values:** `pending_policy_check` → `pending_approval` → `approved` → `reimbursed` → `completed` | `rejected`

---

### GET `/api/v1/expenses`

List expenses with optional filters and cursor-based pagination.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`, `auditor`

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `status` | string | Filter by status (e.g., `pending_approval`) |
| `category` | string | Filter by category (e.g., `meals`) |
| `date_from` | date | Lower bound on expense date (YYYY-MM-DD) |
| `date_to` | date | Upper bound on expense date (YYYY-MM-DD) |
| `merchant` | string | Partial merchant name search |
| `cursor` | string | Pagination cursor from previous response |
| `limit` | integer | Page size (default: 50, max: 100) |

**Response (200):**
```json
{
  "items": [
    {
      "id": "uuid",
      "status": "pending_approval",
      "amount": 145.50,
      "currency": "USD",
      "category": "meals",
      "merchant": "WeWork Cafe",
      "expense_date": "2026-07-08",
      "description": "Client lunch",
      "created_by": "uuid",
      "created_at": "2026-07-09T12:00:00Z",
      "updated_at": "2026-07-09T12:00:00Z"
    }
  ],
  "next_cursor": "base64-encoded-timestamp",
  "total": 42
}
```

---

### GET `/api/v1/expenses/{expense_id}`

Get a single expense by ID.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`, `auditor`

**Response (200):**
```json
{
  "id": "uuid",
  "status": "pending_approval",
  "amount": 145.50,
  "currency": "USD",
  "category": "meals",
  "merchant": "WeWork Cafe",
  "description": "Client lunch",
  "expense_date": "2026-07-08",
  "policy_check_result": null,
  "created_by": "uuid",
  "created_at": "2026-07-09T12:00:00Z",
  "updated_at": "2026-07-09T12:00:00Z"
}
```

**Errors:** `404 Not Found`

---

### PATCH `/api/v1/expenses/{expense_id}`

Update an expense. Triggers async re-policy-check if `amount`, `category`, or `merchant` changes.

**Auth:** `employee` (own), `finance_admin`, `super_admin`

**Request Body:** (partial update)
```json
{
  "amount": 160.00,
  "description": "Updated amount"
}
```

**Response:** Full expense object

---

### DELETE `/api/v1/expenses/{expense_id}`

Soft-delete an expense.

**Auth:** `employee` (own), `finance_admin`, `super_admin`

**Response:** `204 No Content`

---

## Receipts

### POST `/api/v1/receipts/scan`

Upload a receipt image for OCR processing. Returns immediately with a polling URL.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`

**Request:** `multipart/form-data` with field `file` (image file)

**Response (201):**
```json
{
  "receipt_id": "uuid",
  "status": "processing",
  "estimated_seconds": 5,
  "poll_url": "/api/v1/receipts/{receipt_id}/status"
}
```

**Duplicate Detection:** If the same image content (SHA-256) was previously uploaded, returns `status: "completed"` immediately with the existing receipt ID.

---

### GET `/api/v1/receipts/{receipt_id}/status`

Poll the OCR processing status.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`

**Response (200):**
```json
{
  "receipt_id": "uuid",
  "status": "completed",
  "estimated_seconds": 0,
  "poll_url": "/api/v1/receipts/{receipt_id}/status"
}
```

**Status Values:** `pending` → `processing` → `completed` | `failed`

---

## Policies

### POST `/api/v1/policies`

Create a new policy rule.

**Auth:** `finance_admin`, `super_admin`

**Request Body:**
```json
{
  "name": "Meal Cap — Daily",
  "description": "Maximum $75 per meal expense",
  "policy_type": "spending_limit",
  "scope": "per_expense",
  "conditions": {
    "max_amount": 75.00,
    "categories": ["meals", "entertainment"]
  },
  "action": "flag_for_approval",
  "priority": 100,
  "enabled": true
}
```

**Response (201):** Full policy object

---

### GET `/api/v1/policies`

List policy rules with optional filters.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`, `auditor`

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `enabled` | boolean | Filter by enabled/disabled |
| `type` | string | Filter by policy type (e.g., `spending_limit`) |

**Response:** Array of policy objects, ordered by priority then name.

---

### GET `/api/v1/policies/{policy_id}`

Get a single policy rule.

---

### PATCH `/api/v1/policies/{policy_id}`

Update a policy rule. Increments version on each update.

**Auth:** `finance_admin`, `super_admin`

---

### DELETE `/api/v1/policies/{policy_id}`

Soft-delete a policy rule.

**Auth:** `finance_admin`, `super_admin`

**Response:** `204 No Content`

---

### POST `/api/v1/policies/validate`

Dry-run policy validation against an expense. Does not save anything.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`

**Request Body:**
```json
{
  "amount": 150.00,
  "category": "meals",
  "merchant": "Fancy Restaurant",
  "date": "2026-07-09"
}
```

**Response (200):**
```json
{
  "passed": false,
  "violations": [
    {
      "policy_id": "uuid",
      "rule_name": "Meal Cap — Daily",
      "severity": "warning",
      "message": "Amount $150.00 exceeds policy limit of $75.00"
    }
  ],
  "requires_approval": true
}
```

---

## Trips

### POST `/api/v1/trips`

Create a new trip request.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`

**Request Body:**
```json
{
  "name": "Q3 Client Onsite — San Francisco",
  "purpose": "Quarterly business review with Acme Corp",
  "start_date": "2026-08-15",
  "end_date": "2026-08-18",
  "origin": "NYC",
  "destination": "SFO",
  "budget_amount": 3500.00,
  "budget_currency": "USD"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "name": "Q3 Client Onsite — San Francisco",
  "status": "planned",
  "start_date": "2026-08-15",
  "end_date": "2026-08-18",
  "origin": "NYC",
  "destination": "SFO",
  "budget_amount": 3500.00,
  "budget_currency": "USD",
  "created_by": "uuid",
  "created_at": "2026-07-09T12:00:00Z"
}
```

**Status Values:** `planned` → `approved` → `in_progress` → `completed` | `cancelled`

---

### GET `/api/v1/trips`

List trips with optional status filter.

**Auth:** `employee`, `manager`, `finance_admin`, `super_admin`, `auditor`

---

### GET `/api/v1/trips/{trip_id}`

Get a single trip.

---

## Reimbursements

### POST `/api/v1/reimbursements`

Create a reimbursement batch from approved expenses.

**Auth:** `finance_admin`, `super_admin`

**Request Body:**
```json
{
  "expense_ids": ["uuid-1", "uuid-2"],
  "total_amount": 320.50,
  "currency": "USD",
  "payment_method": "ach",
  "notes": "July 2026 batch"
}
```

**Validation:** All referenced expenses must exist and have `status: "approved"`.

**Response (201):**
```json
{
  "id": "uuid",
  "status": "pending",
  "total_amount": 320.50,
  "currency": "USD",
  "payment_method": "ach",
  "employee_id": "uuid",
  "expense_ids": ["uuid-1", "uuid-2"],
  "created_at": "2026-07-09T12:00:00Z",
  "updated_at": "2026-07-09T12:00:00Z"
}
```

---

### GET `/api/v1/reimbursements`

List reimbursement batches with optional status filter.

---

### GET `/api/v1/reimbursements/{reimbursement_id}`

Get a single reimbursement with linked expense IDs.

---

### POST `/api/v1/reimbursements/{reimbursement_id}/approve`

Approve a reimbursement batch for payment.

**Auth:** `finance_admin`, `super_admin`

**Response:** Updated reimbursement object (`status: "approved"`)

---

### POST `/api/v1/reimbursements/{reimbursement_id}/process`

Mark reimbursement as processed (payment sent).

**Auth:** `finance_admin`, `super_admin`

**Response:** Updated reimbursement object (`status: "completed"`)

---

## Audit

### GET `/api/v1/audit/logs`

Query immutable audit logs.

**Auth:** `auditor`, `super_admin`

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `entity_type` | string | Filter by entity type (e.g., `expense`, `reimbursement`) |
| `entity_id` | string | Filter by entity UUID |
| `action` | string | Filter by action (e.g., `created`, `updated`, `approved`) |
| `limit` | integer | Max results (default: 50, max: 200) |

**Response (200):**
```json
[
  {
    "id": "uuid",
    "entity_type": "expense",
    "entity_id": "uuid",
    "action": "created",
    "actor_id": "uuid",
    "changes": {"amount": {"old": null, "new": 145.50}},
    "created_at": "2026-07-09T12:00:00.123456"
  }
]
```

---

### GET `/api/v1/audit/anomalies`

List fraud anomalies detected by the rules engine and/or ML pipeline.

**Auth:** `auditor`, `super_admin`

**Query Parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `severity` | string | Filter by severity (`low`, `medium`, `high`, `critical`) |
| `status` | string | Filter by status (`open`, `investigating`, `resolved`, `false_positive`) |
| `limit` | integer | Max results (default: 50, max: 200) |

**Response (200):**
```json
[
  {
    "id": "uuid",
    "entity_type": "expense",
    "entity_id": "uuid",
    "anomaly_type": "duplicate_submission",
    "severity": "high",
    "score": 0.94,
    "description": "Expense $145.50 at WeWork Cafe submitted twice within 24 hours",
    "status": "open",
    "detected_at": "2026-07-09T12:00:00.123456"
  }
]
```

---

### GET `/api/v1/audit/dashboard`

Compliance dashboard aggregate counts.

**Auth:** `auditor`, `super_admin`

**Response (200):**
```json
{
  "total_audit_events": 1542,
  "open_anomalies": 3,
  "critical_anomalies": 0,
  "compliant_rate": 98.3
}
```

---

## Admin

### GET `/api/v1/admin/users`

List active users in the company.

**Auth:** `finance_admin`, `super_admin`

---

### PATCH `/api/v1/admin/users/{user_id}/role`

Update a user's role.

**Auth:** `super_admin`

**Query Parameters:** `role` — new role value

---

### DELETE `/api/v1/admin/users/{user_id}`

Deactivate a user (soft delete).

**Auth:** `super_admin`

**Response:** `204 No Content`

---

## WebSocket

### `ws://localhost:8000/ws/events`

Real-time event stream for live UI updates.

**Connection:**
1. Connect via WebSocket
2. Send authentication JSON:
```json
{"user_id": "your-uuid"}
```
3. Receive confirmation:
```json
{"event": "connected", "data": {"user_id": "your-uuid"}}
```

**Events:**

| Event | Payload | Description |
|-------|---------|-------------|
| `expense.status_changed` | `{expense_id, old_status, new_status}` | Expense status transition |
| `policy.violation_detected` | `{expense_id, violations}` | Policy check violation |
| `reimbursement.processed` | `{reimbursement_id, status}` | Reimbursement payment update |
| `anomaly.detected` | `{anomaly_id, severity}` | Fraud anomaly alert |

**Heartbeat:** Send `{"event": "ping"}` — server responds `{"event": "pong"}`

---

## Common Errors

| Status | Code | Description |
|--------|------|-------------|
| 400 | `BAD_REQUEST` | Invalid request body or parameters |
| 401 | `UNAUTHORIZED` | Missing or expired JWT token |
| 403 | `FORBIDDEN` | Insufficient role permissions |
| 404 | `NOT_FOUND` | Resource not found |
| 409 | `CONFLICT` | Duplicate resource (email, receipt hash) |
| 422 | `UNPROCESSABLE` | Schema validation failure |
| 429 | `TOO_MANY_REQUESTS` | Rate limit exceeded |

---

## Pagination

List endpoints use **cursor-based pagination**.

1. Call the endpoint without `cursor` to get the first page
2. Use `next_cursor` from the response as the `cursor` query parameter
3. An empty/null `next_cursor` means no more pages

```bash
# First page
curl http://localhost:8000/api/v1/expenses?limit=50

# Next page
curl http://localhost:8000/api/v1/expenses?cursor=<next_cursor>&limit=50
```