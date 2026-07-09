# Changelog

All notable changes to the T&E Agent project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-07-09

### 🎉 Initial MVP Release

The first open-source, MIT-licensed Travel & Expense management platform powered by 5 LangGraph AI agents.

### ✨ Added

#### 🧠 Agent Architecture (5 LangGraph Agents)
- **Expense Agent**: Receipt OCR pipeline (Tesseract + Llama Vision), ML-based categorization, pgvector duplicate detection
- **Policy Enforcement Agent**: JSON-conditions rules engine, priority-based evaluation, human-in-the-loop approval workflows with LangGraph state persistence
- **Reimbursement Agent**: Batch payment orchestration, multi-method support (ACH, wire, check)
- **Travel Booking Agent**: Trip request CRUD, itinerary management (full booking aggregation post-MVP)
- **Audit Trail Agent**: Immutable audit logging, fraud detection (rules + ML), compliance dashboard

#### 🔌 API Endpoints (19 endpoints, OpenAPI/Swagger)
- **Auth**: `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`
- **Expenses**: `POST`, `GET` (list with cursor pagination), `GET /{id}`, `PATCH /{id}`, `DELETE /{id}`
- **Receipts**: `POST /receipts/scan` (upload + OCR), `GET /receipts/{id}/status` (poll)
- **Policies**: `POST`, `GET` (list), `GET /{id}`, `PATCH /{id}`, `DELETE /{id}`, `POST /validate` (dry-run)
- **Trips**: `POST`, `GET` (list), `GET /{id}`
- **Reimbursements**: `POST`, `GET` (list), `GET /{id}`, `POST /{id}/approve`, `POST /{id}/process`
- **Audit**: `GET /audit/logs`, `GET /audit/anomalies`, `GET /audit/dashboard`
- **Admin**: `GET /admin/users`, `PATCH /admin/users/{id}/role`, `DELETE /admin/users/{id}`

#### 🌐 Real-time Events
- WebSocket endpoint at `/ws/events` for live status updates
- Event types: `expense.status_changed`, `policy.violation_detected`, `reimbursement.processed`, `anomaly.detected`
- Redis Pub/Sub event bus for agent-to-agent communication
- Celery task queue for async processing

#### 🗄️ Data Layer
- PostgreSQL 16 with asyncpg driver
- 19 database tables covering multi-tenant T&E data model
- pgvector for similarity-based duplicate detection
- Alembic migrations for schema versioning
- SHA-256 receipt content hashing for exact duplicate detection
- Soft-delete on all entities (`deleted_at`)

#### 🔐 Security & Auth
- JWT-based authentication (HS256) — 15-min access tokens, 7-day refresh tokens
- BCrypt password hashing
- RBAC with 6 roles: employee, manager, finance_admin, super_admin, auditor, api_key
- Endpoint-level role enforcement via `require_role` dependency
- Idempotency key support on mutation endpoints
- Rate limiting infrastructure

#### 🖥️ Frontend (MVP)
- Streamlit dashboard for expense management
- Receipt upload interface
- Policy violation viewer
- Reimbursement status tracking

#### 🐳 Deployment
- Docker Compose orchestration (8 services)
- Dockerfiles for all services
- `.env.example` for configuration
- Multi-stage builds optimized for size

#### 🔄 CI/CD
- GitHub Actions workflow for automated testing
- Code quality checks with linting
- Container image validation

#### 📚 Documentation
- Comprehensive README with badges, tech stack, architecture diagram
- Deployment guide with production considerations
- Database schema reference
- Security guide covering auth, RBAC, and data protection
- OpenAPI-style API reference (docs/api.md)
- Getting started guide with step-by-step tutorial
- Expense workflow deep-dive (5-agent flow)
- Architecture overview with layered diagrams

### 🛠️ Technical Details

| Component | Technology | Version |
|-----------|------------|---------|
| Backend | Python / FastAPI | 3.12+ / 0.115+ |
| Agent Framework | LangGraph | 0.3+ |
| ORM | SQLAlchemy | 2.0+ (async) |
| Task Queue | Celery | 5.4+ |
| Database | PostgreSQL | 16 |
| Cache/Broker | Redis | 7 |
| Object Storage | MinIO | Latest |
| Frontend | Streamlit | Latest |

### 📈 What's Next (Post-MVP)

See [README.md](README.md#-development-roadmap) for the full roadmap.

- Travel booking agent with Amadeus/Skyscanner integration
- Advanced ML-based fraud detection
- ERP connectors (SAP, NetSuite, QuickBooks)
- ACH/payment gateway integration
- React/Next.js frontend
- Mobile app (React Native)
- Kubernetes deployment
- vLLM for on-premise LLM inference