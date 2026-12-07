# Verify running CareerPilot AI services on Windows PowerShell
$ErrorActionPreference = "Stop"

Write-Host "=== Docker Compose Service Status ===" -ForegroundColor Cyan
docker-compose ps

Write-Host "`n=== FastAPI Liveness (/api/v1/health/live) ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/live" | ConvertTo-Json -Depth 4

Write-Host "`n=== FastAPI Readiness (/api/v1/health/ready) ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/health/ready" | ConvertTo-Json -Depth 4

Write-Host "`n=== Streamlit Health (/_stcore/health) ===" -ForegroundColor Cyan
(Invoke-WebRequest -Uri "http://localhost:8501/_stcore/health" -UseBasicParsing).Content

Write-Host "`n=== n8n Health (/healthz) ===" -ForegroundColor Cyan
(Invoke-WebRequest -Uri "http://localhost:5678/healthz" -UseBasicParsing).Content
