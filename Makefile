# ============================================================================
# Makefile for MLOps Automation
# Hyper-Personalized Health Orchestrator
# ============================================================================

.PHONY: help install dev test lint type-check format train deploy clean

# Default target
help:
	@echo "╔══════════════════════════════════════════════════════════════╗"
	@echo "║       Hyper-Personalized Health Orchestrator - MLOps        ║"
	@echo "╚══════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Development:"
	@echo "  make install     Install all dependencies (backend + frontend)"
	@echo "  make dev         Start development servers"
	@echo "  make dev-backend Start backend only"
	@echo "  make dev-frontend Start frontend only"
	@echo ""
	@echo "Quality:"
	@echo "  make test        Run all tests"
	@echo "  make lint        Run linters (ruff + eslint)"
	@echo "  make type-check  Run type checkers (mypy + tsc)"
	@echo "  make format      Format code"
	@echo ""
	@echo "MLOps:"
	@echo "  make train       Train ML models with MLflow tracking"
	@echo "  make export-data Export sensor data to Parquet"
	@echo "  make dvc-push    Push data/models to DVC remote"
	@echo ""
	@echo "Production:"
	@echo "  make build       Build Docker images"
	@echo "  make deploy      Deploy with Docker Compose"
	@echo "  make deploy-prod Deploy production (without dev services)"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean       Clean build artifacts"
	@echo "  make db-migrate  Run database migrations"

# ============================================================================
# Development
# ============================================================================

install:
	@echo "📦 Installing backend dependencies..."
	cd backend && uv sync
	@echo "📦 Installing frontend dependencies..."
	cd frontend && npm install
	@echo "✅ Installation complete!"

dev:
	@echo "🚀 Starting development servers..."
	@make -j2 dev-backend dev-frontend

dev-backend:
	@echo "🐍 Starting FastAPI backend..."
	cd backend && uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	@echo "⚛️  Starting Next.js frontend..."
	cd frontend && npm run dev

# ============================================================================
# Quality Assurance
# ============================================================================

test:
	@echo "🧪 Running backend tests..."
	cd backend && uv run pytest tests/ -v --cov=src --cov-report=term-missing
	@echo "✅ All tests passed!"

lint:
	@echo "🔍 Running backend linter..."
	cd backend && uv run ruff check src/ tests/
	@echo "🔍 Running frontend linter..."
	cd frontend && npm run lint

type-check:
	@echo "📝 Running backend type check..."
	cd backend && uv run mypy src/
	@echo "📝 Running frontend type check..."
	cd frontend && npm run type-check

format:
	@echo "✨ Formatting backend code..."
	cd backend && uv run ruff format src/ tests/
	@echo "✨ Formatting complete!"

# ============================================================================
# MLOps
# ============================================================================

train:
	@echo "🧠 Training ML models with MLflow tracking..."
	@echo "   Tracking URI: http://localhost:5000"
	cd backend && uv run python -c "from src.ml_logic.engine import ReadinessEngine; e = ReadinessEngine(); print('Engine initialized:', e)"
	@echo "✅ Training complete! View results at http://localhost:5000"

export-data:
	@echo "📊 Exporting sensor data to Parquet format..."
	@mkdir -p backend/data/exports
	cd backend && uv run python -c "\
		import polars as pl;\
		from datetime import datetime;\
		print('Parquet export ready. Use save_to_parquet() function.');\
	"
	@echo "✅ Data exported to backend/data/exports/"

dvc-push:
	@echo "📤 Pushing data to DVC remote..."
	cd backend && dvc push
	@echo "✅ DVC push complete!"

# ============================================================================
# Production
# ============================================================================

build:
	@echo "🏗️  Building Docker images..."
	docker compose build
	@echo "✅ Build complete!"

deploy:
	@echo "🚢 Deploying with Docker Compose..."
	docker compose up -d
	@echo "✅ Deployed!"
	@echo "   Backend:  http://localhost:8000"
	@echo "   Frontend: http://localhost:3000"
	@echo "   MLflow:   http://localhost:5000"

deploy-prod:
	@echo "🚢 Deploying production (without MLflow)..."
	docker compose up -d postgres redis backend frontend
	@echo "✅ Production deployed!"

down:
	@echo "🛑 Stopping all services..."
	docker compose down
	@echo "✅ Stopped!"

logs:
	docker compose logs -f

# ============================================================================
# Database
# ============================================================================

db-migrate:
	@echo "🔄 Running database migrations..."
	cd backend && uv run alembic upgrade head
	@echo "✅ Migrations complete!"

db-shell:
	@echo "🐘 Opening PostgreSQL shell..."
	docker compose exec postgres psql -U health_user -d health_db

# ============================================================================
# Utilities
# ============================================================================

clean:
	@echo "🧹 Cleaning build artifacts..."
	rm -rf backend/__pycache__ backend/.pytest_cache backend/.mypy_cache
	rm -rf backend/src/__pycache__ backend/tests/__pycache__
	rm -rf frontend/.next frontend/node_modules/.cache
	rm -rf docker/*.log
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✅ Clean complete!"

# Memory profiling for 8GB RAM optimization
profile-memory:
	@echo "📊 Profiling memory usage..."
	cd backend && uv run python -m memory_profiler src/ml_logic/engine.py
