-- Database initialization script for Docker Compose
-- Runs on first container start

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
-- Note: pgvector and timescaledb require separate images

-- Schema will be created by SQLAlchemy/Alembic
-- This file ensures extensions are available
