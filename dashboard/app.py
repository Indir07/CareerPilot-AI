"""CareerPilot AI - Streamlit Control Center (Phase 1 Foundation)."""

import os
from pathlib import Path
from typing import Any

import httpx
import streamlit as st
import yaml

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
PROFILE_CONFIG_PATH = os.getenv("PROFILE_CONFIG_PATH", "config/profile.default.yaml")


def fetch_backend_health(base_url: str) -> tuple[int | None, dict[str, Any]]:
    """Query the FastAPI readiness endpoint and return status code and payload."""
    try:
        with httpx.Client(timeout=3.0) as client:
            response = client.get(f"{base_url}/api/v1/health")
            return response.status_code, response.json()
    except Exception as exc:
        return None, {"status": "unreachable", "detail": str(type(exc).__name__)}


def load_default_profile(path_str: str) -> dict[str, Any]:
    """Load configurable profile YAML without hardcoding profile fields."""
    candidate = Path(path_str)
    if not candidate.is_absolute():
        cwd_path = Path.cwd() / candidate
        repo_path = Path(__file__).resolve().parents[1] / candidate
        candidate = cwd_path if cwd_path.exists() else repo_path
    if not candidate.exists():
        return {}
    with candidate.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data if isinstance(data, dict) else {}


def main() -> None:
    """Render the Phase 1 Overview and System Health page."""
    st.title("CareerPilot AI")
    st.caption(
        "Autonomous AI-Powered Job Discovery & Application Intelligence Platform — Phase 1"
    )

    with st.sidebar:
        st.header("Platform Status")
        st.info(f"Backend URL: `{BACKEND_URL}`")
        if st.button("Refresh Health Checks", use_container_width=True):
            st.rerun()

    st.subheader("Infrastructure & Service Health")
    status_code, health_payload = fetch_backend_health(BACKEND_URL)

    col_api, col_pg, col_vec, col_redis = st.columns(4)

    with col_api:
        if status_code in (200, 503):
            st.metric("FastAPI Backend", "Online", f"HTTP {status_code}")
        else:
            st.metric("FastAPI Backend", "Unreachable", health_payload.get("detail", "Offline"))

    dependencies = health_payload.get("dependencies", {})
    for col, key, label in [
        (col_pg, "postgres", "PostgreSQL"),
        (col_vec, "pgvector", "pgvector Extension"),
        (col_redis, "redis", "Redis"),
    ]:
        dep = dependencies.get(key, {})
        dep_status = dep.get("status", "unknown")
        latency = dep.get("latency_ms")
        delta = f"{latency} ms" if latency is not None else dep.get("detail", "Unavailable")
        with col:
            st.metric(label, dep_status.capitalize(), delta)

    if status_code not in (200, 503):
        st.warning(
            "Backend API is currently unreachable from the dashboard. "
            "Verify that FastAPI is running and BACKEND_URL is configured correctly."
        )
    elif health_payload.get("status") != "healthy":
        st.warning(
            "FastAPI is running, but one or more backing services (PostgreSQL, pgvector, Redis) "
            "are currently unavailable."
        )
    else:
        st.success("All Phase 1 core services (FastAPI, PostgreSQL, pgvector, Redis) are healthy.")

    st.divider()
    st.subheader("Configured Candidate Profile (YAML)")
    profile_cfg = load_default_profile(PROFILE_CONFIG_PATH)
    if profile_cfg:
        left, right = st.columns(2)
        with left:
            st.markdown("**Target Domains**")
            for item in profile_cfg.get("interests", []):
                st.write(f"- {item}")

            st.markdown("**Job Preferences**")
            prefs = profile_cfg.get("preferences", {})
            st.write(f"- Remote Only: `{prefs.get('remote_only')}`")
            st.write(f"- Eligible Locations: {', '.join(prefs.get('eligible_countries', []))}")
            st.write(f"- Seniority: {', '.join(prefs.get('seniority_levels', []))}")
        with right:
            st.markdown("**Scoring Weights (Deterministic Engine)**")
            weights = profile_cfg.get("scoring_weights", {})
            for criterion, weight in weights.items():
                st.write(f"- `{criterion}`: **{int(float(weight) * 100)}%**")
    else:
        st.info("No profile configuration file found.")

    st.divider()
    st.subheader("Phased Delivery Roadmap")
    st.markdown(
        """
        - **Phase 1 (Active):** Project structure, Docker Compose, PostgreSQL + pgvector,
          Redis, FastAPI, Streamlit, and n8n foundation
        - **Phase 2:** Multi-source job ingestion (Remotive, Arbeitnow, RemoteOK,
          optional Adzuna) and PostgreSQL persistence
        - **Phase 3:** Resume parsing (PDF/DOCX), local Sentence Transformers embeddings,
          and pgvector RAG
        - **Phase 4:** Deterministic job scoring & 5 specialized AI agents
        - **Phase 5:** n8n orchestration workflows, email digests, human-in-the-loop approvals
        - **Phase 6:** Full Application Tracker & Plotly analytics dashboard
        - **Phase 7:** Production hardening, monitoring, CI/CD, and end-to-end verification
        """
    )


if __name__ == "__main__":
    main()
