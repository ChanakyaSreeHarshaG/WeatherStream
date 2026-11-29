# WeatherStream System Architecture

## 1. Business Problem & Project Objectives

### 1.1 Business Problem
Environmental and meteorological conditions profoundly influence human health, transportation, agricultural productivity, energy grid management, and emergency response operations. However, weather observation data and ambient air quality data are produced by disparate systems, sensors, and governmental agencies across disparate APIs with disparate schemas, latencies, coordinate systems, and update frequencies.

Organizations struggle to:
- Correlate real-time weather fluctuations (temperature, humidity, wind, solar radiation) with air pollutant concentrations ($PM_{2.5}$, $PM_{10}$, $O_3$, $NO_2$, $SO_2$, $CO$) in low-latency event streams.
- Reconcile sparse historical observations with sub-hourly incremental sensor readings.
- Process streaming measurements through a governed Lakehouse pipeline that prevents corrupted payloads from entering analytical tiers.
- Maintain cost-effective, zero-cloud-bill local development while retaining enterprise-grade Lakehouse compatibility (Medallion Architecture with Apache Kafka, PostgreSQL, Parquet/Delta, and Databricks).

### 1.2 Project Objectives
1. **Unified Multi-Source Streaming & Batch Ingestion**: Ingest open weather data (e.g., Open-Meteo) and global air quality measurements (e.g., OpenAQ v3) using resilient ingestion workers supporting historical backfill and scheduled incremental polling.
2. **Event Decoupling via Apache Kafka**: Implement real-time publish-subscribe event streams to buffer incoming sensor telemetry and decouple ingestors from downstream consumers.
3. **Structured Lakehouse Medallion Architecture**:
   - **Bronze**: Immutable raw payload ingestion preserving source metadata and arrival timestamps.
   - **Silver**: Deduplicated, cleansed, typed, standardized coordinates, and validated sensor records.
   - **Gold**: Spatio-temporally joined analytical aggregates, Air Quality Health Index (AQHI) calculations, and dimension models.
4. **PostgreSQL Relational Layer**: Maintain pipeline metadata, ingestion checkpoints, watermarks, sensor station registries, and queryable analytical marts for downstream applications.
5. **Databricks & Cloud Lakehouse Interoperability**: Land data in open Parquet/Delta Lake formats on local disk with seamless upload/read compatibility with Databricks workspaces.
6. **Automated Quality Verification**: Enforce data contracts, schema validations, and anomaly checks at each stage transition.
7. **Strict Cost Control**: Ensure 100% free-tier operation with zero cloud billing risk during local development and testing.

---

## 2. High-Level System Architecture

```mermaid
flowchart TD
    subgraph Data_Sources["External Data Sources (100% Free Tiers)"]
        S1["Open-Meteo API<br/>(Weather & Solar)"]
        S2["OpenAQ API v3<br/>(Air Quality Sensors)"]
    end

    subgraph Ingestion_Engine["Ingestion Engine (Python / Asyncio)"]
        W1["Historical Backfill Worker"]
        W2["Incremental Polling Worker"]
        DLQ["Dead Letter Queue (DLQ)"]
    end

    subgraph Event_Streaming["Event Streaming Tier (Kafka)"]
        K1["Topic: weather.raw.stream"]
        K2["Topic: airquality.raw.stream"]
        K3["Topic: system.dlq"]
    end

    subgraph Medallion_Storage["Lakehouse Storage (Local / Delta Lake)"]
        B["Bronze Layer<br/>(Raw JSON / Parquet with Audit Fields)"]
        S["Silver Layer<br/>(Cleaned, Typed, Harmonized Delta / Parquet)"]
        G["Gold Layer<br/>(Enriched AQHI & Spatio-Temporal Aggregates)"]
    end

    subgraph Database_Tier["Relational & Metadata Tier (PostgreSQL)"]
        PG1[("Pipeline Watermarks & Checkpoints")]
        PG2[("Station Metadata & Registry")]
        PG3[("Aggregated Analytical Marts")]
    end

    subgraph Databricks_Tier["Analytics & ML (Databricks / Spark)"]
        DBX["Databricks Workspace<br/>(Delta Engine / PySpark Analytics)"]
    end

    S1 -->|Scheduled Poll / REST| W1
    S1 -->|Incremental Poll / REST| W2
    S2 -->|REST API v3| W1
    S2 -->|REST API v3| W2

    W1 -->|Publish Event| K1
    W1 -->|Publish Event| K2
    W2 -->|Publish Event| K1
    W2 -->|Publish Event| K2
    W1 -.->|Failed Payloads| DLQ
    W2 -.->|Failed Payloads| DLQ
    DLQ -->|Publish| K3

    K1 -->|Stream Consumer| B
    K2 -->|Stream Consumer| B

    B -->|Validation & Cleansing| S
    S -->|Spatio-Temporal Join & Metric Aggregation| G

    W2 <-->|Query / Update Watermarks| PG1
    S -->|Upsert Current State| PG2
    G -->|Sync Analytics| PG3

    G -.->|Landing / Cloud Sync| DBX
```

---

## 3. Component Breakdown & Responsibilities

| Component | Technology | Primary Responsibilities |
|---|---|---|
| **Ingestion Engine** | Python 3.15, HTTPX, Pydantic | Polling external APIs, rate limit management, exponential backoff, checkpointing watermarks. |
| **Event Broker** | Apache Kafka / Redpanda Local | Real-time event buffering, consumer load distribution, partitioning by `station_id` or `geo_hash`. |
| **Bronze Layer** | Parquet / Append-only Object Store | Preserves exact raw payloads with metadata (`ingestion_timestamp`, `source_system`, `partition_date`). |
| **Silver Layer** | Polars / PySpark / Delta Lake | Data standardization: UTC timestamps, metric normalization ($\mu g/m^3$, $^\circ C$), deduplication, range validation. |
| **Gold Layer** | DuckDB / Delta Lake / PostgreSQL | Business-ready metrics: Rolling averages (1h, 8h, 24h), Air Quality Index (AQI/AQHI), meteorological correlation tables. |
| **Relational Database** | PostgreSQL 16+ | Ingestion watermarks, failure audit logs, station metadata registry, fast transactional query endpoints. |
| **Databricks Connector** | Databricks Connect / DBFS REST API | Batch or streaming integration into Databricks workspace clusters for enterprise ML and lakehouse queries. |
| **Data Quality Gate** | Pydantic V2 / Custom Quality Rules | Pre-ingestion schema validation, runtime boundary checks, schema drift alarms. |
| **Orchestration** | Python Cron / Modular Scheduler | Task triggering, backfill execution, health monitoring, error alerts. |

---

## 4. End-to-End Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor Scheduler as Orchestrator / Timer
    participant Ingest as Ingestion Worker
    participant API as External APIs (OpenAQ/Open-Meteo)
    participant Kafka as Apache Kafka
    participant Bronze as Bronze Storage
    participant Silver as Silver Processing
    participant Gold as Gold Processing
    participant PG as PostgreSQL Metadata

    Scheduler->>Ingest: Trigger incremental poll
    Ingest->>PG: Fetch last watermark (timestamp/cursor)
    PG-->>Ingest: Return watermark
    Ingest->>API: Query records where timestamp > watermark
    API-->>Ingest: Return JSON payload
    Ingest->>Kafka: Publish raw event with correlation ID
    Kafka-->>Bronze: Consume and persist raw Parquet
    Bronze->>Silver: Trigger transformation & quality validation
    Note over Silver: Deduplicate, standardize units, check nulls
    Silver->>Gold: Compute moving averages & join weather + air metrics
    Gold->>PG: Sync high-level aggregates & update watermarks
```

---

## 5. Ingestion Strategy: Historical vs. Incremental

### 5.1 Historical Backfill
- **Purpose**: Seed the lakehouse with baseline historical observations (e.g., past 30 to 90 days) for trend analysis and model training.
- **Mechanism**: Chunked temporal queries (day-by-day or week-by-week) respecting API rate limits.
- **State Tracking**: Track completed date windows in PostgreSQL `ingestion_batch_control` table to ensure safe resumption upon interruption.

### 5.2 Incremental Polling
- **Purpose**: Continuously capture new telemetry as sensors report.
- **Mechanism**: Polling at configured intervals (e.g., every 15 minutes for weather, hourly for air quality).
- **Watermarking**: High-watermark tracking based on `measurement_timestamp` recorded in PostgreSQL.

---

## 6. Lakehouse Medallion Architecture

### Bronze Layer (Raw Ingestion)
- **Format**: Partitioned Parquet / JSON Lines.
- **Schema**: Exact source response wrapped in an envelope containing:
  - `payload_id` (UUID)
  - `source_name` (`open_meteo` or `openaq`)
  - `ingested_at_utc` (ISO 8601 Timestamp)
  - `raw_payload` (JSON / Struct)
- **Immutability**: Read-only, append-only. No updates or deletes.

### Silver Layer (Cleansed & Conformed)
- **Format**: Parquet / Delta Lake partitioned by `date(utc_timestamp)` and `country_code` / `location_id`.
- **Transformations**:
  - Unpack raw JSON structures into typed columnar schemas.
  - Standardize all timestamps to UTC ISO-8601.
  - Coordinate precision normalized to 4 decimal places ($\sim 11$m accuracy).
  - Convert temperatures to Celsius ($^\circ C$), pressure to $hPa$, and particulate matter to $\mu g/m^3$.
  - Deduplicate on `(station_id, parameter_name, measurement_timestamp_utc)`.

### Gold Layer (Curated & Aggregated)
- **Format**: Delta Lake / PostgreSQL Marts.
- **Analytical Models**:
  - Spatio-temporal joins linking nearest weather stations to air quality sensors.
  - Rolling 1-hour, 8-hour, and 24-hour mean concentrations.
  - Computed Air Quality Index (AQI) categories (Good, Moderate, Unhealthy for Sensitive Groups, Unhealthy, Hazardous).
  - Weather-Pollutant correlation metrics (e.g., wind speed vs. particulate dispersion).

---

## 7. Data Quality & Contract Enforcement

Every data record must clear automated quality gates before entering Silver:
1. **Schema Validation**: Verified against Pydantic models with strict typing.
2. **Boundary Checks**:
   - Ambient temperature: $-60^\circ C \le T \le +60^\circ C$.
   - Relative humidity: $0\% \le RH \le 100\%$.
   - Particulate matter ($PM_{2.5}$): $0 \le PM_{2.5} \le 1000\,\mu g/m^3$.
   - Wind speed: $0 \le V_{wind} \le 150\,m/s$.
3. **Null Handling**: Critical fields (`timestamp`, `station_id`, `latitude`, `longitude`) must never be null. Records violating this rule route to the Dead Letter Queue (`system.dlq`).

---

## 8. Error Handling, Retries & Dead Letter Queues

- **Transient Network Errors**: Handled using exponential backoff with jitter (initial retry 1s, factor 2.0, max 3 retries).
- **Rate Limit (HTTP 429)**: Respect `Retry-After` response header, pause the worker, and log a warning.
- **Permanent Malformed Payloads**: Payloads failing schema parsing are routed to `system.dlq` in Kafka and recorded in PostgreSQL `failed_payloads` table with the stack trace for forensic analysis.
- **Idempotency**: All writes into Silver and PostgreSQL use deterministic primary keys and upsert logic (`ON CONFLICT DO NOTHING` or `MERGE INTO`).

---

## 9. Security & Credential Governance

- **Zero-Secret Storage**: No tokens, passwords, or connection strings are committed to Git. `.gitignore` strictly protects `.env`.
- **Environment Variables**: All runtime configurations load dynamically from OS environment variables or local `.env`.
- **No Chat Pasting**: Sensitive secrets are configured by the user locally using `.env.example` as a template.

---

## 10. Cost Governance & Free-Tier Guardrails

- **Budget**: Exactly \$0.00.
- **Open-Meteo**: Free for open non-commercial access without API keys; 10,000 daily API calls limit.
- **OpenAQ v3**: Free tier with registered API key; community tier rate limits.
- **Local Infrastructure**: Apache Kafka (or Redpanda single-node container), PostgreSQL, and local disk Parquet storage run locally without cloud hosting fees.
- **Databricks**: Designed for Databricks Community Edition (free) or bringing existing workspaces only upon explicit user approval.
