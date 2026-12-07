# CareerPilot AI

**Autonomous AI-Powered Job Discovery & Application Intelligence Platform**

CareerPilot AI combines Data Engineering pipelines, PostgreSQL + `pgvector` semantic retrieval (RAG), deterministic job compatibility scoring, specialized multi-agent analysis, n8n workflow orchestration, and a Streamlit analytics dashboard.

## Phase 1 Foundation

Phase 1 establishes the core infrastructure and service skeleton:

- **FastAPI Backend (`backend/`)**: Versioned REST API (`/api/v1`), Pydantic settings, structured logging, SQLAlchemy 2.x + Alembic setup, and dependency health checks (`/api/v1/health/live`, `/api/v1/health/ready`).
- **PostgreSQL + pgvector (`database/`)**: Containerized PostgreSQL 16 with `pgvector` enabled and an isolated `n8n` database.
- **Redis**: Backing cache/state store.
- **Streamlit Dashboard (`dashboard/`)**: Control Center displaying real-time backend & dependency health and configurable profile settings.
- **n8n Orchestrator (`n8n/`)**: Containerized workflow engine backed by its own `n8n` PostgreSQL database.

## Quick Start (Windows PowerShell)

1. **Create `.env` from the template** and set strong local passwords / encryption key:

   ```powershell
   Copy-Item .env.example .env
   ```

2. **Start Docker Desktop**, then build and start all services:

   ```powershell
   docker-compose up -d --build
   ```

3. **Verify all services**:

   ```powershell
   .\scripts\verify_services.ps1
   ```

   Service URLs:
   - FastAPI Swagger UI: http://localhost:8000/docs
   - FastAPI Health: http://localhost:8000/api/v1/health/ready
   - Streamlit Dashboard: http://localhost:8501
   - n8n Workflow UI: http://localhost:5678

## Local Python Test Environment (No Live Docker Required)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check backend dashboard
```
