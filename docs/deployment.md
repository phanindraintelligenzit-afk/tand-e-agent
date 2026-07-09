# Deployment Guide

## Docker Compose (MVP)

```bash
docker compose -f deploy/docker-compose.yml up -d
```

### Services
- `api`: FastAPI backend (port 8000)
- `frontend`: Streamlit UI (port 8501)
- `celery-worker`: Async task processing
- `celery-beat`: Scheduled tasks
- `postgres`: Database (port 5432)
- `redis`: Cache + message broker (port 6379)
- `minio`: Object storage (ports 9000, 9001)
- `flower`: Celery monitoring (port 5555)

### Environment Variables
Copy `.env.example` to `.env` and customize:
- `DB_PASSWORD`: PostgreSQL password
- `JWT_SECRET_KEY`: Change in production!
- `MINIO_ACCESS_KEY` / `MINIO_SECRET_KEY`: Storage credentials

## Production Deployment

For production, use Kubernetes with:
- PostgreSQL with Patroni for HA
- Redis Cluster
- vLLM for LLM inference
- CDN for frontend assets
- External Secrets for credential management