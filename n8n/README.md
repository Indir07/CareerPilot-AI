# n8n Workflow Automation (CareerPilot AI)

## Architecture & Persistence Isolation

n8n runs in its own container (`careerpilot-n8n`) and persists workflow metadata,
execution logs, and encrypted credentials in a **dedicated PostgreSQL database (`n8n`)**
rather than sharing tables with the `careerpilot` application database.

## Planned Workflows (Phase 5)

Exported credential-free workflow JSON files will live in `n8n/workflows/`:

1. `01_job_ingestion.json` — Scheduled trigger (every 3 hours) calling FastAPI ingestion endpoints
2. `02_job_matching.json` — Resume-based semantic matching and deterministic scoring
3. `03_company_research.json` — Company background verification for shortlisted jobs
4. `04_application_preparation.json` — Cover letter & outreach draft generation + human approval step
5. `05_email_notifications.json` — HTML job digest via Gmail (after credential setup)
6. `06_error_monitoring.json` — Global Error Trigger workflow logging failures

## Credential Setup (Manual Action via n8n UI)

1. Open n8n at `http://localhost:5678` after starting Docker Compose.
2. Complete the initial owner account setup in the browser.
3. Configure credentials strictly in **n8n UI -> Credentials** (never commit tokens to JSON exports):
   - **Gmail OAuth2** (for Phase 5 job digest notifications)
   - **HTTP Header Auth** (if backend API auth tokens are enabled)
