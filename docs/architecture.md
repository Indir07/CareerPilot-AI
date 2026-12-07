# CareerPilot AI — Architecture Overview

## System Architecture

CareerPilot AI separates orchestration, core API & business logic, storage/vector search, caching, and analytics into modular containerized services:

```
+----------------+       HTTP / REST        +--------------------+
|   Streamlit    | -----------------------> |   FastAPI Backend  |
|   Dashboard    |                          |   (Python 3.12+)   |
|   (:8501)      |                          |      (:8000)       |
+----------------+                          +---------+----------+
                                                      |
+----------------+       Webhooks / REST              | SQLAlchemy / pgvector / Redis
|      n8n       | -----------------------------------+
|  Orchestrator  |                                    |
|   (:5678)      |                 +------------------+------------------+
+-------+--------+                 |                                     |
        |                 +--------v--------+                   +--------v--------+
        | (separate DB)   |   PostgreSQL    |                   |      Redis      |
        +---------------> |   + pgvector    |                   |     (:6379)     |
                          |     (:5432)     |                   +-----------------+
                          +-----------------+
```

## Core Principles

1. **Configuration over Hardcoding:** Candidate skills, target domains, geographic eligibility, exclusions, and scoring weights live in `config/profile.default.yaml` and PostgreSQL tables rather than application logic.
2. **Database Separation:** Application entities and vector embeddings reside in the `careerpilot` database, while n8n persistence resides in the isolated `n8n` database.
3. **Deterministic Scoring + Explainable AI:** Compatibility scores are computed deterministically in Python with hard eligibility gates; LLMs provide grounded analysis and draft generation strictly from verified resume/job evidence.
4. **Human-in-the-Loop Safety:** All outbound emails, cover letters, and application actions require explicit human approval.
5. **Security & Auditability:** Credentials stay out of code and workflow exports; API responses sanitize internal exceptions.
