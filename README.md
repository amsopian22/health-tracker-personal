# Hyper-Personalized Health Orchestrator

AI-powered health monitoring and nutrition recommendation system using wearable sensor data.

## Tech Stack

- **Backend**: FastAPI (Async), PostgreSQL (SQLModel), Redis
- **ML/Data**: Polars, Scikit-learn, MLflow, DVC
- **Frontend**: Next.js (App Router), PWA, Tailwind CSS, Zustand

## Quick Start

```bash
# Backend
cd backend
uv sync
uv run uvicorn src.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Project Structure

```
├── backend/          # FastAPI + ML Engine
├── frontend/         # Next.js PWA
├── docker/           # Dockerfiles
└── Makefile          # MLOps automation
```
