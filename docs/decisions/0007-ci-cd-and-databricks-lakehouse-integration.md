# ADR 0007: Continuous Integration, Databricks Lakehouse Suite & Operational Dashboard Architecture

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Lakehouse Specialist (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
The WeatherStream platform has established all six operational tiers: API Ingestion, Apache Kafka Streaming, Medallion Parquet Landing (Bronze, Silver, Gold), and PostgreSQL Relational Serving. To complete enterprise-grade software delivery and operational readiness:
1. Automated CI/CD must gate all code modifications, enforcing linting and test coverage thresholds (>80%) on every pull request.
2. The lakehouse pipeline must provide complete enterprise Databricks integration (Delta Lake Auto Loader, ACID `MERGE INTO`, and `Z-ORDER` clustering) accessible on a 100% free tier.
3. Operational users and data scientists require an interactive dashboard to visualize live air quality indices, pollutant dispersion correlations, and pipeline ingestion latency.

All solutions must strictly adhere to the **$0.00 zero-cost budget constraint**.

---

## 2. Decision
We implement a **Unified Quality Gate, Databricks Suite, and Interactive Operational Tier**:
1. **GitHub Actions CI/CD Quality Gate**:
   - Automated workflow (`.github/workflows/ci.yml`) triggered on push and pull request.
   - Spins up ephemeral PostgreSQL 16 Alpine service container.
   - Enforces static code quality with `ruff` and test coverage gate (`--cov-fail-under=80`).
2. **Databricks Community Edition Lakehouse Suite**:
   - Three production-grade notebooks (`01_bronze_to_silver_lakehouse.py`, `02_silver_to_gold_marts.py`, `03_gold_to_postgresql_serving.py`).
   - Comprehensive provisioning and operational runbook (`docs/databricks-guide.md`).
   - Executes Delta Lake storage compaction: `OPTIMIZE` with `ZORDER BY (station_id, observation_hour_utc)`.
3. **Interactive Streamlit Operational Dashboard**:
   - `src/dashboard/app.py` delivering real-time AQI gauges, spatial station maps, wind-particulate scatter plots, and watermark latency tracking.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We established an automated GitHub Actions CI/CD testing pipeline with PostgreSQL service containers, authored the third Databricks notebook with Delta Z-Order optimization, published a zero-cost Databricks Community Edition setup guide, and built an interactive Streamlit operational dashboard.

### Question 2: Why was it necessary?
Without continuous integration, regressions can enter the codebase undetected. Without Databricks execution runbooks, running PySpark Delta Lake notebooks requires expensive cloud accounts. Without an interactive dashboard, operational monitoring requires manual psql queries.

### Question 3: What alternatives were considered?
1. *Self-Hosted Jenkins / GitLab Runner*: Discarded due to management overhead and local resource consumption.
2. *Paid AWS / Azure Databricks*: Discarded to maintain the strict **$0.00 zero-cost budget**.
3. *Static Jupyter Matplotlib Charts*: Discarded because static plots lack real-time database polling, interactive geographic zoom, and live parameter filtering.

### Question 4: Why was this approach selected?
GitHub Actions provides free public CI runners with native service containers. Databricks Community Edition provides a permanent $0.00 15.3 GB RAM Spark driver. Streamlit allows pure-Python reactive dashboards without complex web build tooling.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Automated PR gating guarantees >80% test coverage before merge.
  - Complete enterprise PySpark / Delta Lake execution at $0.00 cost.
  - High-performance reactive operational monitoring.
- **Disadvantages**:
  - Databricks Community Edition single-node driver cluster auto-terminates after 2 hours of inactivity.
  - Streamlit dashboard runs as a local web process.

### Question 6: What files, modules, schemas, or workflows are affected?
- `.github/workflows/ci.yml`: Automated CI pipeline configuration.
- `notebooks/databricks/03_gold_to_postgresql_serving.py`: Delta-to-PostgreSQL JDBC notebook and Z-Order optimization.
- `docs/databricks-guide.md`: Step-by-step setup and operational runbook.
- `src/dashboard/app.py`: Streamlit dashboard application.
- `src/dashboard/data_loader.py`: Cached database query adapter for Streamlit.
- `tests/unit/test_dashboard.py`: Automated dashboard data loader unit tests.

### Question 7: How does the implementation reflect this decision?
- `.github/workflows/ci.yml` runs PostgreSQL as a native service container and executes `ruff` and `pytest --cov-fail-under=80`.
- `03_gold_to_postgresql_serving.py` implements Delta `OPTIMIZE` and Spark JDBC writes.
- `app.py` renders interactive AQI gauges, pollutant breakdowns, and wind dispersion plots.

### Question 8: What future limitations or consequences should we understand?
- If the dashboard needs public cloud hosting, it can be hosted on Streamlit Community Cloud linked to a hosted free PostgreSQL database (e.g. Supabase or Neon free tier) without changing the Python codebase.
