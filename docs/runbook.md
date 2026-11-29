# Operations & Incident Runbook

This runbook provides operational instructions for starting, monitoring, stopping, and troubleshooting the WeatherStream data platform in local development and production-like environments.

---

## 1. Local Development Environment Operations

> **REMINDER**: In accordance with [rules.md](../rules.md), do NOT start Docker containers or external cloud services without explicit user approval.

### 1.1 Python Virtual Environment
- **Create Virtual Environment**:
  ```powershell
  python -m venv .venv
  ```
- **Activate Virtual Environment (Windows PowerShell)**:
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Install Dependencies**:
  ```powershell
  pip install -r requirements.txt
  ```

### 1.2 Environment Configuration
Before executing any script, ensure `.env` exists:
```powershell
Test-Path .env
```
If false, copy from template:
```powershell
Copy-Item .env.example .env
```
Ensure required environment variables are set locally.

---

## 2. Pipeline Execution Commands

### 2.1 Historical Backfill Ingestion
Executes an on-demand batch backfill for a specified station and date window:
```powershell
python -m src.ingestion.backfill --source open_meteo --station-id STATION-BERLIN --start-date 2026-10-01 --end-date 2026-10-31
```

### 2.2 Incremental Polling Worker
Executes a single cycle or starts a recurring polling daemon:
```powershell
# Single poll test
python -m src.ingestion.poller --once

# Continuous polling worker
python -m src.ingestion.poller --interval-seconds 900
```

### 2.3 Silver & Gold Transformation Job
Runs the Lakehouse harmonization and quality gate checks:
```powershell
python -m src.transformers.medallion_pipeline --layer silver
python -m src.transformers.medallion_pipeline --layer gold
```

---

## 3. Health Checks & Verification Commands

### 3.1 Local Environment Health Check
```powershell
python -c "import httpx, pydantic, polars; print('Core dependencies OK')"
```

### 3.2 Kafka Connectivity (When Docker is Approved)
```powershell
# Check broker responsiveness
python -m src.utils.kafka_healthcheck
```

### 3.3 PostgreSQL Database Verification (When DB is Approved)
```powershell
# Check database connectivity and migration status
python -m src.utils.db_healthcheck
```

---

## 4. Troubleshooting & Incident Response

### 4.1 Issue: External API Returns HTTP 429 (Too Many Requests)
- **Symptom**: Ingestion worker logs `HTTP 429 Too Many Requests`.
- **Root Cause**: Polling interval too aggressive or burst rate limit exceeded.
- **Remediation**:
  1. The HTTP client automatically backs off with exponential delay.
  2. Increase the polling interval in `.env` (`POLLING_INTERVAL_SECONDS=1800`).
  3. Verify whether daily quotas were reached (Open-Meteo limit is 10,000/day).

### 4.2 Issue: Kafka Consumer Lag Spikes
- **Symptom**: Messages accumulating in `weather.raw.stream` faster than Bronze writer consumes.
- **Root Cause**: Disk I/O bottleneck or uncommitted offsets.
- **Remediation**:
  1. Inspect consumer lag via CLI.
  2. Increase consumer batch size in `src/config/streaming_config.py`.

### 4.3 Issue: Corrupted or Malformed Sensor Payload
- **Symptom**: Records accumulating in `system.dlq` or PostgreSQL `pipeline_dead_letter_records`.
- **Root Cause**: Upstream provider schema update or sensor hardware glitch.
- **Remediation**:
  1. Query `pipeline_dead_letter_records` for recent error patterns.
  2. Update Pydantic schema in `src/models/` if provider changed schema.
  3. Run replay script to drain DLQ:
     ```powershell
     python -m src.utils.dlq_redrive --limit 100
     ```
