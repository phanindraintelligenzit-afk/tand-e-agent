# Architecture Overview

## System Architecture

The T&E Agent follows a layered architecture:

1. **Client Layer**: Streamlit frontend (MVP) communicating via REST + WebSocket
2. **API Gateway**: Traefik/Kong for routing, rate limiting, TLS termination
3. **Backend**: FastAPI with async handlers, SQLAlchemy 2.0 async ORM
4. **Agent Layer**: 5 LangGraph agents with state persistence to PostgreSQL
5. **Message Bus**: Redis Pub/Sub + Celery task queue
6. **Data Layer**: PostgreSQL 16, Redis 7, MinIO/S3

## Agent Communication

- **Events**: Fire-and-forget via Redis Pub/Sub
- **Tasks**: Guaranteed delivery via Celery with retries
- **State**: LangGraph checkpointer in PostgreSQL
- **Discovery**: Service registry (Docker Compose DNS)