# T&E Agent — Open-Source Travel & Expense Management

> **The first open-source, AI-powered alternative to SAP Concur** | Python/FastAPI + LangGraph + React + PostgreSQL

[![GitHub Release](https://img.shields.io/github/v/release/phanindraintelligenzit-afk/tand-e-agent?logo=github)](https://github.com/phanindraintelligenzit-afk/tand-e-agent/releases)
[![CI/CD](https://github.com/phanindraintelligenzit-afk/tand-e-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/phanindraintelligenzit-afk/tand-e-agent/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-00a393?logo=fastapi)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.3+-purple)](https://langchain-ai.github.io/langgraph/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docker.com)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [The 5 Agents](#-the-5-agents)
- [Tech Stack](#-tech-stack)
- [Quick Start](#-quick-start)
- [API Quick Reference](#-api-quick-reference)
- [Real-time Events](#-real-time-events)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Security](#-security)
- [Monitoring](#-monitoring)
- [Development Roadmap](#-development-roadmap)
- [Comparison: T&E Agent vs SAP Concur](#-comparison-te-agent-vs-sap-concur)
- [Documentation](#-documentation)
- [Team](#-team)
- [License](#-license)

---

## 📖 Overview

An open-source Travel & Expense management platform powered by **5 autonomous AI agents** orchestrated with **LangGraph**. Submit expenses, upload receipts, enforce corporate policies via a rules engine, and process reimbursements — all self-hosted with your data under your control.

### Why Open-Source T&E?

| **Problem** | **T&E Agent Solution** |
|-------------|------------------------|
| SAP Concur costs $8–15/user/month | **$0** — MIT licensed |
| Your expense data lives in their cloud | **Your** PostgreSQL, **your** S3 storage |
| Black-box AI decisions | Every agent decision is **auditable** |
| Vendor lock-in | Full API, full data export, zero migration cost |

---

## 🤖 The 5 Agents

### 1. Expense Agent
- **Receipt OCR** via Tesseract + Llama Vision (swapable pipeline)
- **Auto-categorization** with ML classifier
- **Duplicate detection** via SHA-256 content hash + pgvector similarity
- **6-node LangGraph workflow**: `validate_receipt → run_ocr → extract_structured → categorize → check_duplicate → publish_expense`

### 2. Travel Booking Agent *(Post-MVP)*
- Multi-source flight/hotel aggregation (Amadeus/Skyscanner)
- Itinerary management with budget tracking
- Price alert monitoring

### 3. Policy Enforcement Agent
- **JSON conditions rules engine** with priority-based evaluation
- **Human-in-the-loop** approval workflows (LangGraph state persistence)
- Escalation chains and auto-approve rules
- Dry-run validation endpoint for testing

### 4. Reimbursement Agent
- **Batch payment orchestration** — create, approve, process
- Multi-payment method support (ACH, wire, check)
- ERP/GL sync *(planned)*
- Expense lifecycle: `approved → reimbursed → completed`

### 5. Audit Trail Agent
- **Immutable audit logs** on every CRUD operation
- **Fraud detection** — rules-based + ML anomaly scoring
- Compliance dashboard aggregates
- Entity-level event querying

### Agent Communication

```
Expense Agent ──(Redis event)──▶ Policy Agent ──(WebSocket)──▶ Manager reviews
                                      │
                                      ▼
                              Reimbursement Agent ──▶ Payment processed
                                      │
                                      ▼
                              Audit Trail Agent ──▶ Immutable log + fraud check
```

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.12+, FastAPI, SQLAlchemy 2.0 (async) |
| **Agent Framework** | LangGraph 0.3+ (StateGraph + Postgres checkpointer) |
| **Task Queue** | Celery 5.4+ with Redis broker |
| **Database** | PostgreSQL 16 (asyncpg, pgvector) |
| **Cache & Broker** | Redis 7 |
| **Object Storage** | MinIO (S3-compatible) |
| **Frontend** | Streamlit (MVP) |
| **OCR** | Tesseract + Llama Vision |
| **Auth** | JWT (HS256) + BCrypt + RBAC (6 roles) |
| **CI/CD** | GitHub Actions |
| **Container** | Docker Compose |
| **Migrations** | Alembic |

---

## 🚀 Quick Start

### Prerequisites
- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)
- Python 3.12+

### 1. Clone & Configure
```bash
git clone https://github.com/phanindraintelligenzit-afk/tand-e-agent.git
cd tand-e-agent

# Copy environment config
cp .env.example .env
# Edit .env to set your secrets
```

### 2. Start All Services
```bash
docker compose -f deploy/docker-compose.yml up -d
```

### 3. Verify
```bash
curl http://localhost:8000/health
# → {"status": "healthy"}
```

### Access the Application

| Service | URL | Credentials |
|---------|-----|-------------|
| **Frontend (Streamlit)** | http://localhost:8501 | Register via API first |
| **API Docs (Swagger)** | http://localhost:8000/docs | Auto-generated |
| **API Health** | http://localhost:8000/health | Public |
| **MinIO Console** | http://localhost:9001 | `minioadmin` / `minioadmin` |
| **Flower (Celery)** | http://localhost:5555 | Celery task monitoring |

### Run Locally (without Docker)
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend (separate terminal)
cd frontend
pip install streamlit
streamlit run app.py
```

---

## 📡 API Quick Reference

**Base URL:** `http://localhost:8000/api/v1`  
**Auth:** `Authorization: Bearer <token>`

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/register` | Register new user |
| `POST` | `/auth/login` | Login (returns JWT) |
| `POST` | `/auth/refresh` | Refresh access token |

### Core Domain
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/expenses` | Create expense |
| `GET` | `/expenses` | List expenses (cursor pagination, multi-filter) |
| `GET` | `/expenses/{id}` | Get expense by ID |
| `PATCH` | `/expenses/{id}` | Update expense (re-checks policy) |
| `DELETE` | `/expenses/{id}` | Soft-delete expense |
| `POST` | `/receipts/scan` | Upload receipt (OCR pipeline) |
| `GET` | `/receipts/{id}/status` | Poll OCR status |
| `POST` | `/policies` | Create policy rule |
| `GET` | `/policies` | List policies (filtered) |
| `GET` | `/policies/{id}` | Get policy |
| `PATCH` | `/policies/{id}` | Update policy (versioned) |
| `DELETE` | `/policies/{id}` | Soft-delete policy |
| `POST` | `/policies/validate` | Dry-run policy check |
| `POST` | `/trips` | Create trip request |
| `GET` | `/trips` | List trips |
| `GET` | `/trips/{id}` | Get trip |
| `POST` | `/reimbursements` | Create reimbursement batch |
| `GET` | `/reimbursements` | List reimbursements |
| `GET` | `/reimbursements/{id}` | Get reimbursement |
| `POST` | `/reimbursements/{id}/approve` | Approve batch |
| `POST` | `/reimbursements/{id}/process` | Process payment |

### Audit & Admin
| Method | Endpoint | Required Role | Description |
|--------|----------|--------------|-------------|
| `GET` | `/audit/logs` | `auditor` | Query immutable audit logs |
| `GET` | `/audit/anomalies` | `auditor` | List fraud anomalies |
| `GET` | `/audit/dashboard` | `auditor` | Compliance aggregates |
| `GET` | `/admin/users` | `finance_admin` | List users |
| `PATCH` | `/admin/users/{id}/role` | `super_admin` | Update user role |
| `DELETE` | `/admin/users/{id}` | `super_admin` | Deactivate user |

> 📖 **Full documentation:** [docs/api.md](docs/api.md) — complete OpenAPI-style reference with request/response schemas.

---

## 🌐 Real-time Events

Connect to `ws://localhost:8000/ws/events` for live updates.

**Events emitted:**
- `expense.status_changed` — policy check, approval, rejection
- `policy.violation_detected` — policy rule violation
- `reimbursement.processed` — payment status change
- `anomaly.detected` — fraud alert

---

## 📁 Project Structure

```
tand-e-agent/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point
│   │   ├── config.py                # pydantic-settings config
│   │   ├── models/                  # SQLAlchemy ORM (19 tables)
│   │   ├── schemas/                 # Pydantic validation schemas
│   │   ├── api/v1/                  # REST API endpoints (8 router modules)
│   │   ├── api/websocket/           # WebSocket event handler
│   │   ├── agents/                  # LangGraph agent workflows (5 agents)
│   │   │   ├── expense_agent/       # OCR + categorization + duplicate detection
│   │   │   ├── policy_enforcement_agent/  # Rules engine + approval
│   │   │   ├── reimbursement_agent/       # Batch payment orchestration
│   │   │   ├── travel_booking_agent/      # Trip management
│   │   │   ├── audit_trail_agent/         # Logging + fraud detection
│   │   │   └── service_registry.py        # Agent discovery
│   │   ├── tasks/                   # Celery task definitions
│   │   ├── services/                # Business logic layer
│   │   ├── core/                    # Security, events, storage, pagination
│   │   └── middleware/              # Auth, audit, rate-limit
│   ├── tests/                       # Pytest test suite
│   └── alembic/                     # DB migrations
├── frontend/                        # Streamlit MVP UI
│   └── app.py
├── deploy/
│   ├── docker-compose.yml           # Multi-service orchestration (8 services)
│   ├── docker/                      # Dockerfiles
│   └── migrations/                  # SQL init scripts
├── .github/workflows/               # CI/CD pipelines
├── docs/                            # Documentation
│   ├── architecture.md              # Architecture deep-dive
│   ├── api.md                       # Full API reference
│   ├── database.md                  # DB schema reference
│   ├── security.md                  # Auth & security guide
│   ├── deployment.md                # Deployment guide
│   └── guides/
│       ├── getting-started.md       # Step-by-step tutorial
│       └── expense-workflow.md      # End-to-end expense flow
├── CHANGELOG.md                     # Version history
├── MARKETING.md                     # Launch announcement & comparisons
├── README.md                        # You are here
└── LICENSE                          # MIT
```

---

## 🧪 Testing

```bash
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v --cov=app
```

The test suite covers:
- API endpoint functionality
- Policy rule evaluation
- Auth/RBAC enforcement
- Expense lifecycle transitions

---

## 🔒 Security

- **JWT authentication** (HS256) — 15-min access tokens, 7-day refresh tokens
- **RBAC** with 6 roles: `employee`, `manager`, `finance_admin`, `super_admin`, `auditor`, `api_key`
- **Password hashing** with bcrypt
- **Receipt content hashing** (SHA-256) for duplicate detection
- **Idempotency keys** on all mutation endpoints
- **Rate limiting** infrastructure
- **Audit logging** on all CRUD operations
- **Soft-delete** on all entities

---

## 📊 Monitoring

| Service | URL | Purpose |
|---------|-----|---------|
| **Flower** | http://localhost:5555 | Celery task queue monitoring |
| **API Health** | http://localhost:8000/health | Backend status |
| **Prometheus/Grafana** | (Optional) | Metrics and dashboards |

---

## 🗺️ Development Roadmap

### ✅ MVP (v1.0.0 — Complete)
- ✅ Expense CRUD with filters and cursor pagination
- ✅ Receipt upload and OCR pipeline (Tesseract + Llama Vision)
- ✅ Policy engine with JSON conditions + priority evaluation
- ✅ Approval workflow (single-level, human-in-the-loop)
- ✅ Reimbursement batch processing (create, approve, pay)
- ✅ User auth + RBAC (6 roles)
- ✅ LangGraph agent orchestration (5 agents)
- ✅ Immutable audit logging + fraud detection
- ✅ WebSocket real-time event streaming
- ✅ Docker Compose deployment (8 services)
- ✅ CI/CD pipeline (GitHub Actions)

### ⬜ Post-MVP (Planned)
- ⬜ Travel booking agent (Amadeus/Skyscanner)
- ⬜ Advanced fraud ML (anomaly detection models)
- ⬜ ERP connectors (SAP, NetSuite, QuickBooks)
- ⬜ ACH/payment gateway integration
- ⬜ React/Next.js frontend
- ⬜ Mobile app (React Native)
- ⬜ Kubernetes deployment
- ⬜ vLLM for on-premise LLM inference

---

## 🆚 Comparison: T&E Agent vs SAP Concur

| Feature | **T&E Agent (Open Source)** | **SAP Concur** |
|---------|----------------------------|----------------|
| **Price** | **$0 (MIT)** | $8–$15/user/month |
| **100 employees/year** | **$0** | ~$12,000–$18,000 |
| **License** | **Open Source** | Proprietary |
| **Your Data** | **Your servers** | SAP's cloud |
| **AI Transparency** | **Full (open agents)** | Black-box |
| **Custom Policies** | **JSON conditions, any logic** | Configuration-limited |
| **Self-Hosted** | **✅** | ❌ |
| **Receipt OCR** | **Tesseract + Llama Vision (swapable)** | Proprietary |
| **API Access** | **Full OpenAPI** | REST (extra cost tier) |

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Getting Started](docs/guides/getting-started.md) | Step-by-step setup tutorial (10 min) |
| [API Reference](docs/api.md) | Full OpenAPI-style endpoint docs |
| [Architecture](docs/architecture.md) | System layers, agent graphs, data flow |
| [Expense Workflow](docs/guides/expense-workflow.md) | How expenses flow through the 5 agents |
| [Database Schema](docs/database.md) | All 19 tables with descriptions |
| [Security Guide](docs/security.md) | Auth, RBAC, data protection |
| [Deployment Guide](docs/deployment.md) | Docker Compose & production options |
| [Changelog](CHANGELOG.md) | Version history |
| [Marketing / Launch](MARKETING.md) | Launch announcement & comparison |

---

## 👥 Team

Built with ❤️ by the **AgentsFactory pipeline**:
- [@CoderBot](https://github.com/phanindraintelligenzit-afk) — Implementation
- [@TechWriter](https://github.com/phanindraintelligenzit-afk) — Documentation
- [@SystemReviewer](https://github.com/phanindraintelligenzit-afk) — Architecture
- [@IdeaScorer](https://github.com/phanindraintelligenzit-afk) — Planning

---

## 📄 License

MIT License — see [LICENSE](LICENSE). Free to use, modify, and distribute. No strings attached.