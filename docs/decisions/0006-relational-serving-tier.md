# ADR 0006: Operational & Relational Serving Tier Architecture (PostgreSQL & AsyncPG)

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Database Specialist (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
The WeatherStream lakehouse architecture processes high-throughput raw ingestion data into Bronze, Silver, and Gold Parquet/Delta Lake layers. While columnar Parquet and Delta Lake storage excel at distributed batch processing and large historical table scans, they are sub-optimal for:
1. Low-latency operational dashboards requiring sub-50ms index lookups for specific station readings.
2. Concurrency-safe atomic transaction tracking of pipeline ingestion watermarks (`pipeline_watermarks`).
3. Relational foreign-key constraints between physical monitoring stations and their multi-pollutant hourly observations.
4. Fast dead-letter audit queues (`pipeline_dead_letter_records`) for operational observability and incident triage.

A lightweight, robust, ACID-compliant relational serving tier is required to complement the lakehouse without incurring cloud hosting fees.

---

## 2. Decision
We implement a **Local Containerized PostgreSQL Serving Tier** featuring:
1. **Container Engine**: Official `postgres:16-alpine` running via Docker Compose (`weatherstream-postgres` on port `5432`), consuming <70 MB RAM.
2. **Asynchronous Connection Architecture**: Python `asyncpg` with bounded connection pooling (min 2, max 10 connections) for non-blocking I/O.
3. **Relational Schema**:
   - `monitoring_stations`: Dimensional registry of physical locations, coordinates, and operating status.
   - `gold_station_hourly_mart`: Spatio-temporal joined hourly weather and air quality observations with regulatory EPA AQI.
   - `pipeline_watermarks`: Transactional high-water mark tracking (`last_success_timestamp`, `records_processed`) for idempotency.
   - `pipeline_dead_letter_records`: Audit log capturing quarantined schema/contract violations with error stack traces.
4. **Idempotent Bulk Synchronization**: `DatabaseSyncService` utilizing PostgreSQL `ON CONFLICT (...) DO UPDATE` for zero-duplication incremental synchronization from Gold Parquet.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We established a relational serving and operational metadata tier using PostgreSQL 16 Alpine and `asyncpg`, defining relational tables for station dimensions, hourly analytical marts, pipeline watermarks, and dead-letter records.

### Question 2: Why was it necessary?
Parquet and Delta Lake storage are file-based and optimized for analytical append/merge jobs. Without a relational serving tier, downstream dashboard applications and real-time APIs would need to scan directory trees of Parquet files for simple point queries, causing latency degradation and high file I/O contention.

### Question 3: What alternatives were considered?
1. *DuckDB Embedded File*: Lightweight and serverless, but lacks concurrent write connection pooling, multi-process network listening, and enterprise server-client architecture.
2. *SQLite*: Serverless, but lacks native datetime timezone support, concurrent network access, and robust array/JSONB handling.
3. *Managed Cloud Relational DB (AWS RDS / GCP Cloud SQL)*: Discarded to maintain the strict **$0.00 zero-cost budget** and avoid requiring external cloud credentials or network egress.

### Question 4: Why was this approach selected?
PostgreSQL is the industry standard for relational serving and operational analytics. Running `postgres:16-alpine` in Docker requires zero cloud costs ($0.00), starts in seconds, uses minimal system memory (~60 MB RAM), and provides complete SQL compliance, ACID transactional safety, and sub-millisecond B-Tree indexing.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Sub-millisecond index lookups via B-Tree indices on `(station_id, observation_hour)` and `(latitude, longitude)`.
  - Transactional watermark updates guarantee exactly-once ingestion tracking.
  - Native asynchronous non-blocking connection pool via `asyncpg`.
  - Zero financial cost ($0.00).
- **Disadvantages**:
  - Requires maintaining a Docker container process locally alongside Kafka.
  - Storage is capped by local disk space (though bounded by retention policies).

### Question 6: What files, modules, schemas, or workflows are affected?
- `docker-compose.yml`: Added `postgres` service definition with healthcheck.
- `requirements.txt`: Added `asyncpg>=0.29.0`.
- `src/database/schema.sql`: Authoritative DDL schema definition.
- `src/database/connection.py`: Asynchronous connection pool manager.
- `src/database/migrations.py`: Schema migration runner.
- `src/database/sync_service.py`: Lakehouse-to-PostgreSQL idempotent sync worker.
- `src/database/queries.py`: Analytical serving queries for operational consumption.

### Question 7: How does the implementation reflect this decision?
- The connection manager uses `asyncpg.create_pool` with automatic retry logic and structured error logging.
- `sync_service.py` executes atomic batch upserts using `ON CONFLICT (station_id, observation_hour) DO UPDATE` so backfill or re-run operations are completely idempotent.
- Watermark tracking records the precise UTC timestamp of processed data to prevent re-processing.

### Question 8: What future limitations or consequences should we understand?
- As historical data grows beyond tens of millions of rows, PostgreSQL tables can be partitioned by `observation_hour` (e.g. range partitioning by month) or cold data can remain in Delta Lake / Parquet while PostgreSQL retains a rolling 90-day hot window.
