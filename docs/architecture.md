# Architecture Overview

The T&E Agent follows a **layered, event-driven architecture** with 5 autonomous LangGraph agents at its core.

---

## System Layers

```
┌──────────────────────────────────────────────────────┐
│                   Client Layer                        │
│  Streamlit UI  ·  REST API  ·  WebSocket (/ws/events) │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│              FastAPI Backend (ASGI)                    │
│  Auth (JWT/RBAC)  ·  Expenses  ·  Receipts  ·  Policies│
│  Trips  ·  Reimbursements  ·  Audit  ·  Admin          │
│  Rate Limiting  ·  Idempotency  ·  CORS                │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│         Agent Orchestration (LangGraph 0.3+)           │
│                                                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐ │
│  │  Expense │  │  Travel  │  │  Policy  │  │Reimbur-│ │
│  │  Agent   │  │ Booking  │  │Enforcemt │  │sement  │ │
│  │          │  │  Agent   │  │  Agent   │  │ Agent  │ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘ │
│       │              │              │             │     │
│       └──────────────┴──────────────┴─────────────┘     │
│                              │                           │
│                       ┌──────▼──────┐                   │
│                       │   Audit     │                   │
│                       │ Trail Agent │                   │
│                       └─────────────┘                   │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│           Message Bus (Redis Pub/Sub + Celery 5.4)     │
│  · Event bus: fire-and-forget domain events            │
│  · Task queue: guaranteed delivery with retries        │
│  · Scheduled tasks: celery-beat for batch processing   │
└──────────────────────┬───────────────────────────────┘
                       │
┌──────────────────────▼───────────────────────────────┐
│               Data Layer                                │
│  PostgreSQL 16 (asyncpg)  ·  Redis 7  ·  MinIO/S3      │
│  · LangGraph checkpointer (Postgres) for agent state    │
│  · pgvector for similarity search (duplicate detection) │
│  · Alembic for schema migrations                        │
└──────────────────────────────────────────────────────┘
```

---

## Agent Communication Model

| Pattern | Technology | Use Case |
|---------|-----------|----------|
| **Events** | Redis Pub/Sub | Fire-and-forget notifications (`expense.created`, `policy.violation_detected`) |
| **Tasks** | Celery + Redis | Guaranteed async processing (OCR, batch payment, ERP sync) |
| **State** | LangGraph Checkpointer (PostgreSQL) | Resumable agent workflows with human-in-the-loop |
| **Real-time** | WebSocket | Live UI updates (status changes, approval requests) |
| **Discovery** | Docker Compose DNS | Service-to-service resolution |

### Agent State Persistence

Each LangGraph agent persists its state to PostgreSQL via `PostgresSaver`. This enables:
- **Resumability**: Long-running approval workflows survive restarts
- **Human-in-the-loop**: Managers can pause, review, and resume workflows
- **Audit**: Every state transition is recorded

---

## Expense Agent Graph

The Expense Agent processes receipts through 6 nodes in a linear DAG:

```
validate_receipt → run_ocr → extract_structured → categorize → check_duplicate → publish_expense → END
```

Each node is a pure function that reads/writes the shared `ExpenseAgentState` TypedDict.

---

## 5-Agent Data Flow

### Lifecycle of an Expense

```
1. User uploads receipt
         │
         ▼
2. Expense Agent (OCR + categorization + duplicate check)
         │
         ▼
3. Policy Enforcement Agent (rules engine + approval workflow)
         │
         ├─ Approved → 4. Reimbursement Agent (batch payment)
         │
         └─ Rejected → Notify user (via WebSocket)
         │
         ▼
5. Audit Trail Agent (immutable log + fraud detection)
```

### Approved-to-Reimbursed Flow

```
Expense created (pending_policy_check)
    → Policy check passes (pending_approval)
    → Manager approves (approved)
    → Added to reimbursement batch (reimbursed)
    → Payment processed (completed)
    → ERP synced (closed)
```

---

## Database Schema (19 tables)

| Table | Purpose |
|-------|---------|
| `companies` | Multi-tenant company configuration |
| `users` | Employees, managers, admins (6 roles) |
| `expenses` | Core expense records |
| `receipts` | OCR-processed receipt images |
| `policies` | Configurable policy rules |
| `expense_policy_checks` | Policy evaluation audit |
| `approval_workflows` | Approval chain configuration |
| `expense_approvals` | Individual approval decisions |
| `trips` | Travel requests |
| `travel_bookings` | Flights, hotels, cars |
| `reimbursements` | Payment batches |
| `expense_reimbursements` | Expense → reimbursement linking |
| `payment_transactions` | Individual payment attempts |
| `audit_logs` | Immutable audit trail |
| `fraud_anomalies` | ML/rule-detected anomalies |
| `integrations` | ERP/payment gateway connections |
| `agent_states` | LangGraph persistence |
| `sessions` | Refresh token storage |
| `api_keys` | Programmatic access keys |

---

## Security Architecture

- **Auth**: JWT (HS256) — 15-min access tokens, 7-day refresh tokens
- **RBAC**: 6 roles (employee, manager, finance_admin, super_admin, auditor, api_key)
- **Storage**: MinIO presigned URLs with 15-min expiry
- **Receipts**: SHA-256 content hashing for duplicate detection
- **Idempotency**: Mutation endpoints support idempotency keys
- **Audit**: All CRUD operations logged to immutable `audit_logs` table

---

## Deployment Topology

### MVP (Docker Compose)

| Service | Role | Port |
|---------|------|------|
| `api` | FastAPI backend | 8000 |
| `frontend` | Streamlit UI | 8501 |
| `celery-worker` | Async task processing | — |
| `celery-beat` | Scheduled tasks | — |
| `postgres` | Primary database | 5432 |
| `redis` | Cache + message broker | 6379 |
| `minio` | S3-compatible object storage | 9000 / 9001 |
| `flower` | Celery monitoring | 5555 |

### Production (Kubernetes — planned)

- PostgreSQL with Patroni for HA
- Redis Cluster
- vLLM for LLM inference
- CDN for frontend assets
- External Secrets for credential management