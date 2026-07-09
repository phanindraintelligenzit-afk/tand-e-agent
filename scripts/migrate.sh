#!/bin/bash
# Run database migrations
cd "$(dirname "$0")/../backend"
alembic upgrade head
echo "✅ Migrations applied"