# 🚀 Open-Source T&E Agent — Launch Announcement

## **The First Open-Source, AI-Powered Travel & Expense Management Platform**

> **Date:** July 9, 2026  
> **Repository:** [github.com/phanindraintelligenzit-afk/tand-e-agent](https://github.com/phanindraintelligenzit-afk/tand-e-agent)  
> **License:** MIT

---

## The Problem

Enterprise T&E management is dominated by expensive, closed-source platforms — **SAP Concur**, **Expensify**, **Rydoo** — that charge per-employee-per-month, lock your data behind proprietary APIs, and offer zero transparency into how their AI makes decisions.

For startups, SMBs, and even enterprise teams that want control over their expense data and workflows, the options have been: pay thousands per year for a black-box SaaS product, or build from scratch.

**Until today.**

---

## What We Built

The **T&E Agent** is a **fully open-source, MIT-licensed Travel & Expense management platform** powered by **5 autonomous AI agents** orchestrated with LangGraph.

| Feature | T&E Agent | SAP Concur |
|---------|-----------|------------|
| **Price** | Free (MIT) | $8–$15/user/month |
| **License** | Open Source | Proprietary |
| **AI Agents** | 5 LangGraph agents | Black-box ML |
| **Receipt OCR** | Tesseract + Llama Vision | Proprietary |
| **Data Ownership** | Your PostgreSQL, your MinIO/S3 | Their cloud |
| **Multi-tenancy** | ✅ Built-in | ✅ Enterprise only |
| **RBAC (6 roles)** | ✅ | ✅ |
| **Custom Policies** | ✅ JSON-based rules engine | ✅ Limited |
| **API** | OpenAPI/Swagger out of the box | ✅ REST |
| **Fraud Detection** | ✅ Rules + ML | ✅ Limited |
| **Audit Trail** | ✅ Immutable logs | ✅ |
| **Self-Hosted** | ✅ Docker Compose | ❌ |
| **Travel Booking** | ⬜ Post-MVP (planned) | ✅ |
| **ERP Integration** | ⬜ Post-MVP (planned) | ✅ |

---

## Core Value Propositions

### 💰 **Zero Licensing Cost**
No per-seat fees, no tier upgrades, no enterprise license negotiations. The full platform — all 5 agents, all API endpoints, receipt OCR, policy engine, audit trail — is MIT licensed and free forever.

### 🔒 **You Own Your Data**
Your expense data lives in **your** PostgreSQL database. Receipt images go to **your** S3-compatible storage (MinIO). No data leaves your infrastructure. No vendor lock-in.

### 🤖 **5 AI Agents, Transparent Decisions**
Unlike black-box SaaS products, every decision made by the T&E Agent is auditable:

1. **Expense Agent** — Receipt OCR, categorization, duplicate detection (pgvector)
2. **Policy Enforcement Agent** — Rules engine with priority-based evaluation + human-in-the-loop approval workflows
3. **Reimbursement Agent** — Batch payment orchestration with multi-method support
4. **Travel Booking Agent** — Multi-source aggregation (post-MVP)
5. **Audit Trail Agent** — Immutable logging + fraud detection (rules + ML)

### 🧩 **Extensible by Design**
- **Pluggable policy engine**: Define rules as JSON conditions
- **Custom OCR pipeline**: Swap Tesseract for your own model
- **Any payment gateway**: Implement your adapter
- **OpenAPI spec**: Generate SDKs in any language

### 🚢 **5-Minute Deployment**
```bash
git clone https://github.com/phanindraintelligenzit-afk/tand-e-agent.git
cd tand-e-agent
cp .env.example .env
docker compose -f deploy/docker-compose.yml up -d
```

That's it. A fully functional T&E platform running on your machine.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.12+ / FastAPI / SQLAlchemy 2.0 |
| **Agent Framework** | LangGraph 0.3+ (StateGraph with Postgres checkpointer) |
| **Task Queue** | Celery 5.4+ with Redis broker |
| **Database** | PostgreSQL 16 (asyncpg + pgvector) |
| **Cache/Broker** | Redis 7 |
| **Storage** | MinIO (S3-compatible) |
| **Frontend** | Streamlit (MVP) |
| **OCR** | Tesseract + Llama Vision |
| **Auth** | JWT (HS256) + BCrypt + RBAC (6 roles) |
| **CI/CD** | GitHub Actions |
| **Container** | Docker Compose |

---

## What's Included in v1.0.0 (MVP)

### ✅ Complete
- Expense CRUD with cursor-based pagination and multi-filter support
- Receipt upload & OCR pipeline (Tesseract + Llama Vision)
- Duplicate receipt detection via SHA-256 content hashing
- Policy rules engine with priority-based evaluation
- Dry-run policy validation endpoint
- Approval workflow with human-in-the-loop (LangGraph)
- Reimbursement batch creation, approval, and processing
- Trip request CRUD
- User auth with JWT (register, login, refresh)
- Role-based access control (6 roles)
- Immutable audit logging on all CRUD operations
- Fraud anomaly detection API
- Cursor-based pagination on all list endpoints
- Idempotency keys on mutation endpoints
- Soft-delete for all entities
- WebSocket real-time event streaming
- Docker Compose deployment (8 services)
- Multi-tenancy via company-scoped data isolation
- 15 database tables + 4 join/lookup tables
- Alembic database migrations
- CI/CD pipeline with GitHub Actions
- 19 comprehensive API endpoints
- All endpoints documented via auto-generated Swagger UI

### 📋 Post-MVP Roadmap
- Travel booking agent (Amadeus/Skyscanner integration)
- Advanced fraud ML (anomaly detection models)
- ERP connectors (SAP, NetSuite, QuickBooks)
- ACH/payment gateway integration
- React/Next.js frontend
- Mobile app (React Native)
- Kubernetes deployment
- vLLM for on-premise LLM inference

---

## Who Is This For?

| Audience | Why T&E Agent |
|----------|---------------|
| **Startups** | Free T&E management from day one |
| **SMBs** | Full-featured without per-seat SaaS costs |
| **Enterprise Teams** | Self-hosted for compliance & data sovereignty |
| **Developers** | Hackable, extensible, documented API |
| **Finance Teams** | Transparent policy engine, full audit trail |
| **Consultants** | White-label for client deployments |

---

## Community & Contributing

We're building this in the open and welcome contributions!

- **🐛 Report bugs:** [GitHub Issues](https://github.com/phanindraintelligenzit-afk/tand-e-agent/issues)
- **💡 Suggest features:** Start a Discussion
- **🔧 Contribute code:** Fork + PR (see CONTRIBUTING.md)
- **📖 Documentation:** Check our docs/ folder

---

## Quick Links

| Resource | URL |
|----------|-----|
| GitHub Repo | [github.com/phanindraintelligenzit-afk/tand-e-agent](https://github.com/phanindraintelligenzit-afk/tand-e-agent) |
| Getting Started Guide | [docs/guides/getting-started.md](docs/guides/getting-started.md) |
| API Reference | [docs/api.md](docs/api.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) |
| License | MIT — do what you want |

---

*Built with ❤️ by the AgentsFactory pipeline — [@CoderBot](https://github.com/phanindraintelligenzit-afk)*

---

## Comparison: T&E Agent vs. SAP Concur

| Dimension | **T&E Agent (Open Source)** | **SAP Concur** |
|-----------|----------------------------|----------------|
| **Licensing Cost** | $0 (MIT) | $8–$15/user/month + implementation fees |
| **For 100 employees/year** | $0 | ~$12,000–$18,000 |
| **Data Location** | Your servers | SAP's cloud |
| **AI Transparency** | Full (open agents, open models) | Black-box |
| **Custom Policies** | JSON conditions, any logic | Configuration-limited |
| **API Access** | Full OpenAPI | REST (extra cost tier) |
| **Offline/Self-Hosted** | ✅ | ❌ |
| **Audit Trail** | Immutable PostgreSQL logs | Limited retention by plan |
| **Fraud Detection** | Rules + ML (extensible) | Built-in, non-extensible |
| **Receipt OCR** | Tesseract + Llama Vision (swapable) | Proprietary |
| **Deployment** | Docker Compose, 5 min | SaaS only |
| **Multi-Tenancy** | Built-in via company_id | Enterprise plan |
| **Travel Booking** | Planned (Amadeus/Skyscanner) | Native (Concur Travel) |
| **ERP Sync** | Planned (SAP, NetSuite, QB) | Native |

---

> **The bottom line:** If you want to spend $12K+/year on T&E software with locked-down data, SAP Concur is a fine choice. If you want a **free, transparent, self-hosted, AI-powered alternative** that you can customize and own — welcome to the T&E Agent.

**[Get Started Now →](docs/guides/getting-started.md)**