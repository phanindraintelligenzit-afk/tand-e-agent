# T&E Agent — Open-Source Travel & Expense Management

> **SAP Concur Alternative** | Python/FastAPI + LangGraph + React + PostgreSQL

[![CI/CD](https://github.com/phanindraintelligenzit-afk/tand-e-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/phanindraintelligenzit-afk/tand-e-agent/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/)

An open-source Travel & Expense management platform powered by 5 AI agents: **Expense Agent**, **Travel Booking Agent**, **Policy Enforcement Agent**, **Reimbursement Agent**, and **Audit Trail Agent**.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.12+

### Run with Docker Compose
```bash
# Clone the repo
git clone https://github.com/phanindraintelligenzit-afk/tand-e-agent.git
cd tand-e-agent

# Copy environment config
cp .env.example .env

# Start all services
docker compose -f deploy/docker-compose.yml up -d
```

### Access the Application
| Service | URL |
|---------|-----|
| **Frontend (Streamlit)** | http://localhost:8501 |
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **API Health** | http://localhost:8000/health |
| **MinIO Console** | http://localhost:9001 |
| **Flower (Celery)** | http://localhost:5555 |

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

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Client Layer                       │
│  Streamlit UI  ·  REST API  ·  WebSocket            │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              FastAPI Backend (REST + WS)              │
│  Auth  ·  Expenses  ·  Receipts  ·  Policies         │
│  Trips  ·  Reimbursements  ·  Audit                  │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│            Agent Orchestration (LangGraph)           │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  │
│  │Expens│  │Travel│  │Policy│  │Reimb │  │Audit │  │
│  │Agent │  │Agent │  │Agent │  │Agent │  │Agent │  │
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘  │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│         Message Bus (Redis Pub/Sub + Celery)         │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│          Data Layer                                   │
│  PostgreSQL 16  ·  Redis 7  ·  MinIO/S3             │
└─────────────────────────────────────────────────────┘
```

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.12+, FastAPI, SQLAlchemy 2.0 |
| **Agent Framework** | LangGraph 0.3+ |
| **Task Queue** | Celery 5.4+ with Redis broker |
| **Database** | PostgreSQL 16 (asyncpg) |
| **Cache** | Redis 7 |
| **Storage** | MinIO (S3-compatible) |
| **Frontend** | Streamlit (MVP) |
| **Auth** | JWT (HS256) + BCrypt |
| **CI/CD** | GitHub Actions |
| **Container** | Docker Compose |

## 📡 API Endpoints

### Core Domain
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/expenses` | Create expense |
| `GET` | `/api/v1/expenses` | List expenses (filtered) |
| `POST` | `/api/v1/receipts/scan` | Upload receipt (OCR pipeline) |
| `POST` | `/api/v1/policies` | Create policy rule |
| `POST` | `/api/v1/policies/validate` | Dry-run policy check |
| `POST` | `/api/v1/reimbursements` | Create reimbursement batch |
| `POST` | `/api/v1/trips` | Create trip request |

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/auth/register` | Register new user |
| `POST` | `/api/v1/auth/login` | Login (returns JWT) |
| `POST` | `/api/v1/auth/refresh` | Refresh access token |

### Real-time
| Endpoint | Protocol | Events |
|----------|----------|--------|
| `/ws/events` | WebSocket | expense.status_changed, policy.violation_detected, reimbursement.processed |

## 🤖 The 5 Agents

### 1. Expense Agent
- Receipt OCR via Tesseract + Llama Vision
- Auto-categorization with ML
- Duplicate detection via pgvector similarity

### 2. Travel Booking Agent (Post-MVP)
- Multi-source flight/hotel aggregation
- Itinerary management
- Price alert monitoring

### 3. Policy Enforcement Agent
- Rules engine with priority-based evaluation
- Approval workflow with human-in-the-loop (LangGraph)
- Escalation chains and auto-approve rules

### 4. Reimbursement Agent
- Batch payment orchestration
- ERP/GL sync
- Multi-payment method support

### 5. Audit Trail Agent
- Immutable audit logs
- Fraud detection (rules-based + ML)
- Compliance reporting

## 📁 Project Structure

```
tand-e-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings via pydantic-settings
│   │   ├── models/              # SQLAlchemy ORM (15 tables)
│   │   ├── schemas/             # Pydantic validation schemas
│   │   ├── api/v1/              # REST API endpoints
│   │   ├── agents/              # LangGraph agent workflows
│   │   ├── tasks/               # Celery task definitions
│   │   ├── services/            # Business logic
│   │   ├── core/                # Security, events, storage
│   │   └── middleware/           # Auth, audit, rate-limit
│   ├── tests/                   # Pytest test suite
│   └── alembic/                 # DB migrations
├── frontend/                    # Streamlit MVP UI
│   └── app.py
├── deploy/
│   ├── docker-compose.yml       # Multi-service orchestration
│   ├── docker/                  # Dockerfiles for each service
│   └── migrations/              # SQL init scripts
├── .github/workflows/           # CI/CD pipelines
└── docs/                        # Documentation
```

## 🧪 Testing

```bash
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v --cov=app
```

## 🔒 Security

- JWT-based authentication with role-based access control
- 6 roles: employee, manager, finance_admin, super_admin, auditor, api_key
- Password hashing with bcrypt
- Receipt content hashing for duplicate detection
- Idempotency keys on mutation endpoints
- Rate limiting infrastructure
- Audit logging on all CRUD operations

## 📊 Monitoring

- **Flower**: Celery task queue monitoring at http://localhost:5555
- **API Health**: http://localhost:8000/health
- **Prometheus/Grafana**: (Optional) Metrics and dashboards

## 🔄 Development Roadmap

### MVP (Complete)
- ✅ Expense CRUD with filters and pagination
- ✅ Receipt upload and OCR pipeline
- ✅ Policy engine with rule checking
- ✅ Approval workflow (single-level)
- ✅ Reimbursement batch processing
- ✅ User auth + RBAC
- ✅ LangGraph agent orchestration
- ✅ Audit logging
- ✅ Docker Compose deployment
- ✅ CI/CD pipeline

### Post-MVP (Planned)
- ⬜ Travel booking agent (Amadeus/Skyscanner)
- ⬜ Advanced fraud ML
- ⬜ ERP connectors (SAP, NetSuite, QuickBooks)
- ⬜ ACH/payment gateway integration
- ⬜ React/Next.js frontend
- ⬜ Mobile app (React Native)
- ⬜ Kubernetes deployment

## 👥 Team

Built with ❤️ by [@CoderBot](https://github.com/phanindraintelligenzit-afk) as part of the AgentsFactory pipeline.

## 📄 License

MIT License — see [LICENSE](LICENSE)
