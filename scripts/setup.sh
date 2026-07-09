#!/bin/bash
# Setup script for T&E Agent development environment

set -e

echo "🔧 Setting up T&E Agent development environment..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "❌ Docker required. Install from https://docker.com"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3.12+ required"; exit 1; }

# Copy env file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "📝 Created .env from .env.example"
fi

# Backend setup
echo "📦 Installing backend dependencies..."
cd backend
pip install -r requirements.txt 2>/dev/null || pip install -r requirements.txt --break-system-packages 2>/dev/null || true
cd ..

echo "✅ Setup complete!"
echo ""
echo "To run: docker compose -f deploy/docker-compose.yml up -d"
echo "Frontend: http://localhost:8501"
echo "API docs: http://localhost:8000/docs"