# Expense Workflow — How Expenses Flow Through the 5 Agents

This document traces a single expense from creation to reimbursement, detailing how each of the 5 AI agents processes it.

---

## Workflow Diagram

```
                         ┌──────────────────────────┐
                         │  1. EXPENSE AGENT         │
                         │  ┌──────────────────┐     │
            Receipt ─────▶  │ validate_receipt │     │
                         │  └────────┬─────────┘     │
                         │  ┌────────▼─────────┐     │
                         │  │    run_ocr        │     │
                         │  │  (Tesseract +     │     │
                         │  │   Llama Vision)   │     │
                         │  └────────┬─────────┘     │
                         │  ┌────────▼─────────┐     │
                         │  │extract_structured │     │
                         │  └────────┬─────────┘     │
                         │  ┌────────▼─────────┐     │
                         │  │   categorize      │     │  ML classifier
                         │  └────────┬─────────┘     │
                         │  ┌────────▼─────────┐     │
                         │  │ check_duplicate   │     │  pgvector
                         │  │  (pgvector sim)  │     │
                         │  └────────┬─────────┘     │
                         │  ┌────────▼─────────┐     │
                         │  │publish_expense    │─────┼──▶ Redis event: expense.created
                         │  └──────────────────┘     │
                         └──────────┬───────────────┘
                                    │
                                    ▼
                         ┌──────────────────────────┐
                         │  2. POLICY ENFORCEMENT    │
                         │     AGENT                 │
                         │                           │
                         │  Receives event ──────────│──▶ Load active policies
                         │  Evaluates conditions     │    (priority-ordered)
                         │                           │
                         │  ┌─────────────────────┐  │
                         │  │ All rules pass?      │  │
                         │  │  ├─ YES → auto-approve│  │
                         │  │  └─ NO → flag for    │  │
                         │  │         approval     │  │
                         │  └─────────────────────┘  │
                         │                           │
                         │  ┌─────────────────────┐  │
                         │  │ Needs approval?      │  │
                         │  │  ├─ YES → notify    │──│──▶ WebSocket to manager
                         │  │  │       manager    │  │
                         │  │  └─ NO → approve   │  │
                         │  └─────────────────────┘  │
                         │                           │
                         │  Publishes event ─────────│──▶ Redis: policy.result
                         └──────────┬───────────────┘
                                    │
             ┌──────────────────────┼──────────────────────┐
             │                      │                      │
             ▼                      ▼                      ▼
    ┌─────────────────┐  ┌─────────────────┐  ┌────────────────────┐
    │  APPROVED        │  │  PENDING        │  │  REJECTED          │
    │  Auto-policy     │  │  APPROVAL       │  │  Policy violation  │
    │  check passed    │  │  Manager review │  │  Cannot override   │
    └────────┬────────┘  └────────┬────────┘  └─────────┬──────────┘
             │                    │                      │
             │              ┌─────▼──────┐               │
             │              │ Manager    │               │
             │              │ approves?  │               │
             │              │  ├─ YES ───┼───────────────┤
             │              │  └─ NO ────┼── Rejected    │
             │              └────────────┘               │
             │                                           │
             ▼                                           ▼
    ┌─────────────────┐                        ┌─────────────────┐
    │  3. REIMBURSE-   │                        │ Notify user     │
    │     MENT AGENT   │                        │ Reason provided │
    │                  │                        └─────────────────┘
    │  Batches approved│
    │  expenses        │
    │  Creates payment │
    │  batch           │
    │  Processes via   │
    │  ACH/wire/check  │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────────────────────────────┐
    │  4. TRAVEL BOOKING AGENT (Post-MVP)     │
    │  (Linked trips use reservation data)    │
    └─────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────┐
    │  5. AUDIT TRAIL AGENT                   │
    │                                         │
    │  Records immutable logs across ALL      │
    │  agents and API operations              │
    │                                         │
    │  Runs fraud detection (rules + ML):     │
    │  - Duplicate submissions                │
    │  - Unusual patterns                     │
    │  - Policy circumvention attempts        │
    │                                         │
    │  Generates compliance reports           │
    └─────────────────────────────────────────┘
```

---

## Step-by-Step: End-to-End Flow

### 1. Expense Agent — Ingestion & Enrichment

**Trigger:** User submits an expense via REST API or uploads a receipt.

**Nodes in the LangGraph workflow:**

| Node | What happens | Technology |
|------|-------------|------------|
| `validate_receipt` | Checks receipt exists, has metadata | Python validation |
| `run_ocr` | Extracts text from receipt image | Tesseract + Llama Vision |
| `extract_structured` | LLM parses OCR text into fields | LLM (LangChain) |
| `categorize` | ML model assigns category (meals, travel, etc.) | scikit-learn / custom classifier |
| `check_duplicate` | Searches pgvector for similar receipts | PostgreSQL + pgvector |
| `publish_expense` | Fires `expense.created` event to Redis | Redis Pub/Sub |

**Output:** Expense record with `status: "pending_policy_check"` + Redis event.

### 2. Policy Enforcement Agent — Validation & Approval

**Trigger:** Celery task picks up the `expense.created` event.

**Rules Engine:**

Policies are stored in the `policies` table with a JSON `conditions` field. Example:

```json
{
  "max_amount": 75.00,
  "categories": ["meals", "entertainment"]
}
```

**Evaluation order:**
1. Load all enabled policies for the company (ordered by `priority` ASC)
2. For each policy, evaluate its conditions against the expense
3. Collect violations

**Outcomes:**

| Result | Action |
|--------|--------|
| All policies pass | Auto-approve expense (`status: "approved"`) |
| Some policies flag | Set `status: "pending_approval"`, notify manager via WebSocket |
| Hard policy violation | Set `status: "rejected"`, notify user |

**Human-in-the-loop:** The manager receives a WebSocket event, reviews the expense, and approves or rejects it via the API.

### 3. Reimbursement Agent — Payment Processing

**Trigger:** Finance admin creates a reimbursement batch from approved expenses.

**Flow:**
1. Validate all selected expenses are `status: "approved"`
2. Create reimbursement batch (`status: "pending"`)
3. Link expenses via `expense_reimbursements` join table
4. Update each expense to `status: "reimbursed"`
5. Finance admin approves batch → `status: "approved"`
6. Payment gateway processes → `status: "completed"`
7. (Planned) ERP sync → `status: "closed"`

**Payment Methods:** ACH, wire transfer, check (configurable per company).

### 4. Travel Booking Agent — Trip Context (Post-MVP)

> **Note:** The Travel Booking Agent is a post-MVP feature. The MVP includes the trip CRUD endpoints but the agent's full booking capabilities (Amadeus/Skyscanner integration, price alerts) are planned.

When active, this agent:
- Aggregates flight/hotel data from multiple sources
- Manages itineraries
- Links expenses back to their parent trip
- Monitors price changes and sends alerts

### 5. Audit Trail Agent — Immutable Logging & Fraud Detection

**Runs continuously across all operations:**

```
┌─────────────────────┐
│ Every API call      │──▶ AuditLog: {entity_type, entity_id, action, actor_id, changes}
├─────────────────────┤
│ Every status change │──▶ AuditLog: expense.status_changed (pending_policy_check → pending_approval)
├─────────────────────┤
│ Fraud detection     │──▶ FraudAnomaly: {type, severity, score, description}
│ - Duplicate submit  │
│ - Policy circumvention│
│ - Pattern anomaly   │
└─────────────────────┘
```

**Fraud Detection (rules + ML):**

| Rule/Model | Description |
|------------|-------------|
| Duplicate receipt | SHA-256 content hash match across any time window |
| Same-day same-merchant | Multiple expenses at same merchant on same date |
| Policy threshold riding | Repeated expenses just under policy limits |
| Amount pattern anomaly | Expense amount deviates significantly from user/team baseline |

---

## Expense Status Lifecycle

```
                     ┌──────────────┐
                     │    DRAFT     │
                     └──────┬───────┘
                            │
                     ┌──────▼───────┐
                     │pending_policy│
                     │    _check    │
                     └──────┬───────┘
                            │
              ┌─────────────┼─────────────┐
              │             │             │
       ┌──────▼──────┐ ┌───▼────┐ ┌──────▼──────┐
       │  APPROVED   │ │pending │ │  REJECTED   │
       │ (auto-pass) │ │approval│ │ (violation) │
       └──────┬──────┘ └───┬────┘ └─────────────┘
              │            │
              │      ┌─────▼──────┐
              │      │  Manager   │
              │      │ approves?  │
              │      │  ├─ YES    │
              │      │  └─ NO ────┼──▶ REJECTED
              │      └────────────┘
              │
       ┌──────▼──────┐
       │ REIMBURSED  │
       └──────┬──────┘
              │
       ┌──────▼──────┐
       │  COMPLETED  │
       └─────────────┘
```

---

## Event-Driven Architecture Detail

```
┌────────────┐     ┌─────────────┐     ┌──────────────┐
│  API Call  │────▶│  FastAPI    │────▶│ Redis Pub/Sub │
│  POST      │     │  Handler    │     │  (Event Bus)  │
│  /expenses │     │             │     └──────┬───────┘
└────────────┘     └─────────────┘            │
                                              ▼
                                      ┌──────────────┐
                                      │  Celery Task  │
                                      │    Worker     │
                                      │  (Subscriber) │
                                      └──────┬───────┘
                                             │
                                     ┌───────▼────────┐
                                     │ Policy Agent   │
                                     │ LangGraph      │
                                     │ Workflow       │
                                     └───────┬────────┘
                                             │
                                     ┌───────▼────────┐
                                     │ WebSocket Send │
                                     │ (UI Update)    │
                                     └────────────────┘
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Async policy check** | Expense creation returns immediately; policy check is non-blocking |
| **Postgres for agent state** | LangGraph checkpointer enables resumable human-in-the-loop workflows |
| **SHA-256 receipt dedup** | Content-addressed storage prevents duplicate submissions |
| **Cursor pagination** | Scales to thousands of expenses without offset drift |
| **Soft deletes** | All entities use `deleted_at` for data recovery and audit |