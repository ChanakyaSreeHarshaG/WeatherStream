# WeatherStream 🌤️📊

> **Production-Grade Real-Time & Historical Weather and Air Quality Data Engineering Lakehouse Platform.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-weatherstreamapi.streamlit.app-38bdf8?style=for-the-badge&logo=streamlit&logoColor=white)](https://weatherstreamapi.streamlit.app/)
[![GitHub Repository](https://img.shields.io/badge/GitHub-ChanakyaSreeHarshaG%2FWeatherStream-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/ChanakyaSreeHarshaG/WeatherStream)
[![Architecture: Medallion](https://img.shields.io/badge/Architecture-Medallion%20(Bronze%20%E2%86%92%20Silver%20%E2%86%92%20Gold)-10b981?style=for-the-badge)]()
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%20%7C%203.15-3776ab?style=for-the-badge&logo=python&logoColor=white)]()
[![Kafka: 3.8 KRaft](https://img.shields.io/badge/Apache%20Kafka-3.8%20(KRaft)-231f20?style=for-the-badge&logo=apachekafka&logoColor=white)]()
[![PostgreSQL: 16](https://img.shields.io/badge/PostgreSQL-16%20Alpine-4169e1?style=for-the-badge&logo=postgresql&logoColor=white)]()
[![Automated Tests](https://img.shields.io/badge/Automated%20Tests-58%20Passed%20(100%25)-success?style=for-the-badge)]()
[![Cost: $0 Free Tier](https://img.shields.io/badge/Cost-%240.00%20Zero--Cost%20Budget-brightgreen?style=for-the-badge)]()

---

### 🌐 Live Production Application
🔗 **Interactive Web Dashboard**: [**https://weatherstreamapi.streamlit.app/**](https://weatherstreamapi.streamlit.app/)  
*Hosted on Streamlit Community Cloud with automatic continuous deployment from GitHub.*

---

## 1. System Architecture Blueprint

WeatherStream implements a distributed **Medallion Lakehouse Architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold)** combining event streaming, contract-driven physics validation, spatial analytics, relational metadata serving, and an executive visual intelligence interface.

![WeatherStream Real-Time Lakehouse Architecture](docs/assets/weatherstream_architecture.png)

```mermaid
flowchart TD
    subgraph SOURCETIER["1. External Telemetry Ingestion (Free-Tier APIs)"]
        OM["Open-Meteo Weather API<br/>(Global Hourly NWP Forecast & Reanalysis)"]
        OA["OpenAQ REST API v3<br/>(Continuous Ambient Air Quality Monitors)"]
    end

    subgraph INGESTIONTIER["2. Asynchronous Ingestion & Contracts"]
        RL["Token Bucket Rate Limiter<br/>(429 Backoff & Concurrency Guards)"]
        HC["Async HTTPX Client Engine<br/>(Connection Pooling & Retries)"]
        PV["Pydantic v2 Schema Gate<br/>(Gate 1 Pre-Ingestion Guard)"]
    end

    subgraph STREAMINGTIER["3. Event Streaming Bus (Apache Kafka 3.8 KRaft)"]
        KP["AIOKafkaProducer<br/>(acks=all, Idempotent, Partition Key: station_id)"]
        TK1["Topic: weather.raw.stream"]
        TK2["Topic: airquality.raw.stream"]
        TK3["Topic: system.dlq"]
        KC["AIOKafkaConsumer<br/>(At-Least-Once, Manual Commit after Disk Flush)"]
    end

    subgraph MEDALLIONTIER["4. Medallion Lakehouse Storage (Parquet / Delta)"]
        BRONZE["Bronze Layer (Snappy Parquet)<br/>source=*/date=*<br/>Raw Immutable Audit Envelopes"]
        SILVER["Silver Layer (Snappy Parquet)<br/>domain=*/date=*<br/>Physics Bounds, Unit Normalization, Deduplication"]
        GOLD["Gold Layer (Snappy Parquet)<br/>hourly_mart/date=*<br/>Haversine Spatial Joins & US EPA AQI Marts"]
    end

    subgraph SERVINGTIER["5. Operational Serving & Relational Metadata (PostgreSQL 16)"]
        PG_STAT["monitoring_stations<br/>(Active Sensor Station Registry)"]
        PG_WM["pipeline_watermarks<br/>(Incremental Checkpointing & State)"]
        PG_MART["gold_station_hourly_mart<br/>(30,500+ Rows, Sub-40ms SQL Aggregations)"]
        PG_DLQ["pipeline_dead_letter_records<br/>(Quarantine JSONB Forensic Table)"]
    end

    subgraph DASHBOARDTIER["6. Visual Intelligence Cockpit (Streamlit & Plotly)"]
        ST_APP["Streamlit Community Cloud App<br/>(Dark Navy UI, Multi-Page Analytics)"]
        ST_CACHE["In-Memory Cache Layer<br/>(@st.cache_data ttl=120)"]
        ST_PROV["Data Provider Abstraction<br/>(Live PostgreSQL with Automatic Demo Fallback)"]
    end

    OM --> HC
    OA --> HC
    RL --> HC
    HC --> PV
    PV --> KP
    PV -.->|Schema Drift Failure| TK3

    KP -->|Key: station_id| TK1
    KP -->|Key: station_id| TK2
    KP -.->|Serialization Exception| TK3

    TK1 --> KC
    TK2 --> KC
    KC --> BRONZE

    BRONZE -->|Silver Calibration & Gate 2 Physics| SILVER
    SILVER -->|Haversine Spatial Join & EPA AQI| GOLD

    GOLD -->|DatabaseSyncService Upsert| PG_MART
    SILVER -->|Station Registration| PG_STAT
    HC <-->|Check & Update State| PG_WM
    TK3 -->|DLQ Ingestion| PG_DLQ

    PG_MART --> ST_PROV
    ST_PROV --> ST_CACHE
    ST_CACHE --> ST_APP
```

---

## 2. Executive Visual Intelligence Dashboard

WeatherStream features an executive, dark navy glassmorphic dashboard running live in production at [**weatherstreamapi.streamlit.app**](https://weatherstreamapi.streamlit.app/):

![WeatherStream Environmental Intelligence Dashboard](docs/assets/weatherstream_dashboard.png)

### Key Dashboard Capabilities
- **4 Top KPI Metric Cards**: Real-time ambient temperature, relative humidity, $PM_{2.5}$ density ($\mu g/m^3$), and pipeline data completeness with dynamic directional indicators.
- **Dual Hero Trend Visualizations**:
  - *Temperature Dynamics*: Continuous seasonal ambient temperatures.
  - *Air Quality & $PM_{2.5}$ Smog Trend*: Visualizing clean monsoon baselines ($\sim 18\,\mu g/m^3$) through post-monsoon crop-residue burning and winter smog spikes ($> 200\,\mu g/m^3$).
- **Clean 6-Month Monthly Aggregations**: Sub-40ms SQL grouping (`DATE_TRUNC('month')`) plotting exactly 6 distinct monthly ticks (`Jun`, `Jul`, `Aug`, `Sep`, `Oct`, `Nov`) without barcode-like date clutter.
- **Inter-City Cross-Regional Benchmarking**: Instant comparative rankings across major Indian metropolitan hubs (Delhi, Mumbai, Bengaluru, Kolkata, Chennai, Hyderabad, Ahmedabad, Jaipur) with metric switching.
- **Criteria Pollutant Circular Gauges**: Radial gauges for $PM_{2.5}, PM_{10}, NO_2$ and overall regulatory AQI category index.
- **Five Dedicated Analytics Pages**:
  1. *Environmental Overview*: Executive high-level monitoring cockpit.
  2. *Weather Analytics*: Meteorological physics distributions, dew points, and temperature-humidity correlations.
  3. *Air Quality Analytics*: Criteria pollutant scatter matrices and AQI category pie distributions.
  4. *City Comparison*: Cleanest vs most polluted leaderboards with **one-click UTF-8 CSV data export**.
  5. *Pipeline Health*: End-to-end Medallion stage checklist (Bronze, Silver, Gold) with throughput sparklines.
- **Dual-Mode Architectural Resilience**: Operates against live Lakehouse PostgreSQL tables, with graceful fallback to realistic deterministic synthetic demo data (`⚠️ DEMO DATA`) when running offline or without cloud credentials.

---

## 3. The Engineering Challenge & Solution

### The Core Problem
1. **Disparate Scientific Schemas**: Meteorological models (Open-Meteo) and atmospheric air pollution sensors (OpenAQ / CPCB) publish via completely different update frequencies, coordinate grids, and payload formats.
2. **Missing Spatial Linkages**: Air quality sensors are fixed at physical roadside or institutional locations (e.g., Anand Vihar, New Delhi), while meteorological observations are captured at airports or numerical weather prediction grid points.
3. **Dirty Telemetry & Sensor Drift**: Optical particle counters frequently produce negative baseline readings (e.g. $-3.0\,\mu g/m^3$), physical outliers, or report in mismatched scientific units ($ppm$, $ppb$, $\mu g/m^3$, $mg/m^3$).
4. **Lakehouse Scalability vs. Cost**: Teams need streaming throughput and historical multi-month analytical depth without incurring cloud infrastructure bills.

### The WeatherStream Solution
- **Zero-Cost ($0.00) Infrastructure**: Engineered entirely on free-tier APIs (Open-Meteo, OpenAQ v3), local Docker containers (Kafka KRaft, PostgreSQL 16), and free Streamlit Community Cloud hosting.
- **Kafka KRaft Decoupling**: Eliminates ZooKeeper operational overhead; buffers traffic bursts and provides partition-key ordering by `station_id`.
- **Gate 1 Contract Validation**: Pydantic v2 schemas reject malformed JSON before it can enter the streaming bus, routing corrupted events to Dead Letter Queues (`system.dlq`).
- **Gate 2 Physics Calibration**: Clamps baseline drift ($-5.0 \le val < 0 \to 0.0\,\mu g/m^3$ with audit flag), converts gas pollutants ($NO_2, SO_2, CO, O_3$) using the **Ideal Gas Law** at standard temperature and pressure ($24.45\text{ L/mol}$), and validates meteorological plausibility ($-60^\circ C \le T \le 60^\circ C$).
- **Spatio-Temporal Haversine Matching**: Dynamically joins each air quality monitor to its nearest weather station within a 50 km radius using great-circle spherical trigonometry.
- **Regulatory AQI Engine**: Implements the official **US EPA Air Quality Index piecewise linear interpolation formula** across all criteria pollutants to classify health advisory categories (*Good*, *Moderate*, *Unhealthy*, *Very Poor*, *Hazardous*).
- **Sub-40ms Query Acceleration**: Direct PostgreSQL SQL aggregations (`DATE_TRUNC`, `TO_CHAR`) paired with Streamlit in-memory caching (`@st.cache_data(ttl=120)`) for instantaneous page rerenders.

---

## 4. Technology Stack & Design Decisions

| Category | Technology | Rationale & Trade-offs | Relevant ADR |
| :--- | :--- | :--- | :--- |
| **Ingestion Engine** | Python 3.11+, HTTPX, Asyncio | Non-blocking asynchronous networking, connection pooling, and exponential backoff retry policies. | [ADR 0001](docs/decisions/0001-api-ingestion-strategy.md) |
| **Contract Enforcement** | Pydantic v2 | Sub-millisecond compiled C-Rust validation; Gate 1 data quality filter preventing downstream schema drift. | [ADR 0001](docs/decisions/0001-api-ingestion-strategy.md) |
| **Event Streaming Bus** | Apache Kafka 3.8.0 (KRaft) | KRaft consensus eliminates ZooKeeper entirely, cutting memory footprint by >50%. AIOKafka producer guarantees idempotent delivery (`acks=all`). | [ADR 0002](docs/decisions/0002-kafka-streaming-architecture.md) |
| **Lakehouse Storage** | PyArrow & Apache Parquet | Columnar storage with Snappy compression cuts disk storage by 80% vs JSON while enabling predicate pushdown. | [ADR 0003](docs/decisions/0003-bronze-landing-format.md) |
| **Harmonization Engine** | Polars & PySpark | Vectorized SIMD-accelerated DataFrame execution for unit conversion and sensor calibration; Databricks Delta Lake compatibility. | [ADR 0004](docs/decisions/0004-silver-harmonization-strategy.md) |
| **Spatial Analytics & AQI** | Haversine Formula & EPA Model | Great-circle spatial join within 50 km radius + regulatory multi-pollutant US EPA AQI sub-index calculations. | [ADR 0005](docs/decisions/0005-gold-layer-aggregations.md) |
| **Serving Layer** | PostgreSQL 16 Alpine, asyncpg | Transactional pipeline watermarks, active station registry, DLQ quarantine table, and indexed Gold Mart serving. | [ADR 0006](docs/decisions/0006-postgresql-serving-schema.md) |
| **Visual Analytics** | Streamlit, Plotly, HTML/CSS | Dark navy glassmorphism, responsive Plotly charts with rolling averages, and sub-millisecond cached rerenders. | [ADR 0008](docs/decisions/0008-plotly-streamlit-environmental-dashboard.md) |
| **Containerization & CI/CD** | Docker, Multi-Stage Builds | Multi-stage, non-root user containerization (`Dockerfile`) and automated GitHub Actions test pipelines. | [ADR 0007](docs/decisions/0007-observability-dead-letter-queue.md) |

---

## 5. Repository Directory Structure

```text
WeatherStream/
├── .github/
│   └── workflows/ci.yml            # Automated CI pipeline (lint, tests, coverage)
├── .streamlit/
│   └── config.toml                 # Streamlit dark navy theme & client navigation settings
├── data/                           # Partitioned Parquet Lakehouse Storage
│   ├── bronze/                     # source={source_name}/date={YYYY-MM-DD}/*.parquet
│   ├── silver/                     # domain={domain_name}/date={YYYY-MM-DD}/*.parquet
│   └── gold/                       # hourly_mart/date={YYYY-MM-DD}/*.parquet
├── docs/                           # Project Titan Comprehensive Documentation
│   ├── assets/                     # High-res architecture & dashboard screenshots
│   ├── decisions/                  # Architecture Decision Records (ADRs 0001 - 0008)
│   ├── cost-and-limitations.md     # $0 cost budget & API quota limits
│   ├── data-dictionary.md          # Schemas across Bronze, Silver, Gold, and PostgreSQL
│   ├── data-quality.md             # Gate 1 & Gate 2 validation thresholds and DLQ
│   ├── data-sources.md             # Open-Meteo & OpenAQ v3 endpoint specifications
│   ├── databricks-guide.md         # Zero-cost PySpark & Delta Lake guide on Databricks
│   ├── DEPLOYMENT_GUIDE.md         # Streamlit Cloud, Docker, and Render deployment guide
│   ├── EVERYTHING_ABOUT_PROJECT.md # Deep-dive master interview and production guide
│   ├── implementation-log.md       # Chronological session-by-session implementation log
│   ├── runbook.md                  # Operational runbook, recovery, and service management
│   └── testing.md                  # Testing framework, test cases, and quality gates
├── notebooks/                      # Databricks Lakehouse PySpark Notebooks
│   ├── 01_bronze_to_silver_lakehouse.py
│   └── 02_silver_to_gold_analytics.py
├── scripts/                        # Utility & operational maintenance scripts
│   └── generate_social_assets.py   # High-resolution social architecture asset generator
├── src/
│   ├── dashboard/                  # Streamlit Multi-Page Web Application
│   │   ├── app.py                  # Main dashboard entrypoint & page router
│   │   ├── config.py               # Color tokens, constants, and city catalogs
│   │   ├── styles.py               # Custom CSS glassmorphic stylesheet injection
│   │   ├── components/             # Reusable UI widgets (cards, charts, top bar, sidebar)
│   │   ├── data/                   # Data provider abstraction (live, demo, and cached)
│   │   └── pages/                  # 5 functional pages (Overview, Weather, AQI, Comparison, Health)
│   ├── database/                   # PostgreSQL Serving Layer
│   │   ├── connection.py           # Async connection pool manager (asyncpg)
│   │   ├── migrations.py           # Idempotent DDL migrations (stations, marts, watermarks, DLQ)
│   │   └── sync_service.py         # Gold mart batch upsert and watermark checkpointing
│   ├── ingestion/                  # External Data Ingestion
│   │   ├── clients.py              # Open-Meteo & OpenAQ v3 async HTTP clients
│   │   ├── historical_backfill.py  # 6-month continuous backfill pipeline (30,500+ mart rows)
│   │   ├── landing_writer.py       # Snappy Parquet Bronze raw file partitioner
│   │   └── rate_limiter.py         # Token bucket asynchronous rate limiters
│   ├── models/                     # Schema Enforcement
│   │   ├── envelopes.py            # Bronze raw audit wrapper envelopes
│   │   ├── openaq.py               # OpenAQ v3 API response schemas
│   │   └── weather.py              # Open-Meteo forecast and reanalysis schemas
│   ├── streaming/                  # Apache Kafka Streaming Engine
│   │   ├── config.py               # Kafka broker, topic, and consumer group configurations
│   │   ├── consumer.py             # At-Least-Once raw stream consumer with manual commit
│   │   ├── pipeline_runner.py      # End-to-end continuous ingestion and streaming runner
│   │   └── producer.py             # Idempotent async producer with station-key routing
│   └── transformers/               # Harmonization & Analytics
│       ├── aqi_calculator.py       # Regulatory US EPA Air Quality Index sub-index engine
│       ├── gold_aggregator.py      # Gold hourly mart generator & DuckDB aggregations
│       ├── silver_cleaner.py       # Gate 2 physics calibration & chemical unit conversions
│       └── spatial_joiner.py       # Great-circle Haversine spatial nearest-neighbor matcher
├── tests/                          # Automated Quality Gate (58 tests, 100% pass rate)
│   ├── contract/                   # External API response contract tests (RESPX mocked)
│   ├── integration/                # Kafka streaming, database sync, and client tests
│   ├── test_dashboard_components.py# Plotly chart builders & component tests
│   ├── test_dashboard_providers.py # Live, demo, and cached data provider tests
│   └── unit/                       # Unit tests for cleaner, aggregator, rate limiter, database
├── Dockerfile                      # Production-ready multi-stage non-root container
├── docker-compose.yml              # Local infrastructure: Kafka 3.8 (KRaft) & PostgreSQL 16
├── requirements.txt                # Production Python dependencies
├── pytest.ini                      # Pytest runner configuration
└── rules.md                        # Project Titan mandatory engineering directives
```

---

## 6. Quick Start Guide

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (for local Kafka & PostgreSQL)
- Git

### 1. Clone & Set Up Virtual Environment
```bash
git clone https://github.com/ChanakyaSreeHarshaG/WeatherStream.git
cd WeatherStream

python -m venv .venv
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Linux/macOS:
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
*(Optional)* Add an OpenAQ API Key in `.env` if you have one. WeatherStream functions fully without one using OpenAQ's public tier and Open-Meteo's open endpoints.

### 3. Spin Up Local Infrastructure (Kafka & PostgreSQL)
```bash
docker compose up -d
```
Verify that `weatherstream-kafka` (port 9092) and `weatherstream-postgres` (port 5432) are healthy:
```bash
docker compose ps
```

### 4. Run Idempotent Database Migrations
```bash
python -c "import asyncio; from src.database.migrations import DatabaseMigrationManager; asyncio.run(DatabaseMigrationManager().apply_all_migrations())"
```

### 5. Ingest Live Telemetry Stream
Run the continuous streaming pipeline runner:
```bash
python -m src.streaming.pipeline_runner --interval 300
```

### 6. Run 6-Month Historical Backfill Pipeline
To backfill 30,500+ continuous hourly records covering June to November 2026 across major Indian stations:
```bash
python src/ingestion/historical_backfill.py
```

### 7. Launch the Interactive Dashboard Locally
```bash
streamlit run src/dashboard/app.py
```
Open your browser to [**http://localhost:8501**](http://localhost:8501).

---

## 7. Cloud Deployment Guide

WeatherStream is architected for zero-cost cloud deployment:

### Deploy to Streamlit Community Cloud (Recommended — 2 Minutes)
1. Fork or push this repository to your GitHub account.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) with GitHub.
3. Click **"New app"** $\rightarrow$ select your repo $\rightarrow$ Branch: `main` $\rightarrow$ Main file path: `src/dashboard/app.py`.
4. Click **"Deploy!"**.
5. Your dashboard will be live with free HTTPS and automatic CI/CD redeployment on every `git push`!

*(Detailed instructions for Docker, Hugging Face Spaces, and Render are available in [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md).)*

---

## 8. Automated Quality Gate & Testing

WeatherStream enforces a strict quality gate with **58 automated tests** covering contract testing, unit validations, streaming serialization, and dashboard components.

```bash
# Run the entire test suite with coverage
pytest -v --cov=src
```

### Quality Gate Summary
- **Contract Tests (`tests/contract/`)**: Validates that Open-Meteo and OpenAQ schemas match physical expectations using RESPX HTTP mocking.
- **Unit Tests (`tests/unit/`)**: Validates Gate 2 physics rules, Ideal Gas Law gas conversions, Haversine spatial math, and rate limiter token buckets.
- **Integration Tests (`tests/integration/`)**: Tests live and mocked streaming pipelines, Kafka offset commits, and PostgreSQL batch upserts.
- **Dashboard Component Tests (`tests/test_dashboard_*.py`)**: Validates Plotly chart generators, categorical array sorting, and data provider contracts (Live, Demo, and Cached).
- **Result**: **58 Passed in ~16s (100% Pass Rate)**.

---

## 9. Comprehensive Documentation Index

| Documentation File | Description |
| :--- | :--- |
| [**architecture.md**](architecture.md) | Authoritative system architecture blueprint and component contracts |
| [**rules.md**](rules.md) | Mandatory Project Titan engineering governance and operating principles |
| [**CHANGELOG.md**](CHANGELOG.md) | Chronological record of all updates adhering to Keep a Changelog |
| [**docs/DEPLOYMENT_GUIDE.md**](docs/DEPLOYMENT_GUIDE.md) | Step-by-step production deployment guide for Streamlit Cloud and Docker |
| [**docs/EVERYTHING_ABOUT_PROJECT.md**](docs/EVERYTHING_ABOUT_PROJECT.md) | In-depth technical interview guide, tool comparisons, and architecture deep-dive |
| [**docs/data-dictionary.md**](docs/data-dictionary.md) | Complete schemas for Bronze, Silver, Gold, and PostgreSQL serving tables |
| [**docs/data-quality.md**](docs/data-quality.md) | Gate 1 & Gate 2 validation rules, physical bounds, and DLQ forensics |
| [**docs/data-sources.md**](docs/data-sources.md) | API specs, parameters, free quotas, and endpoints (OpenAQ v3, Open-Meteo) |
| [**docs/databricks-guide.md**](docs/databricks-guide.md) | Zero-cost setup & PySpark Delta Lake execution on Databricks Community Edition |
| [**docs/runbook.md**](docs/runbook.md) | Operational runbook, startup procedures, health checks, and failure recovery |
| [**docs/testing.md**](docs/testing.md) | Testing strategy, test suites, contract mocking, and coverage reports |
| [**docs/cost-and-limitations.md**](docs/cost-and-limitations.md) | Zero-cost budget audit, rate limit ceilings, and resource footprints |
| [**docs/decisions/**](docs/decisions/) | Architecture Decision Records (ADRs 0001 through 0008) |

---

## 10. Data Source Attribution & Licensing

- **Meteorological Telemetry**: Powered by [Open-Meteo](https://open-meteo.com/) (Open-Meteo Numerical Weather Prediction Models, CC BY 4.0).
- **Air Quality Telemetry**: Powered by [OpenAQ](https://openaq.org/) (Global Ambient Air Quality Telemetry from Central Pollution Control Board / State Pollution Control Boards, CC BY 4.0).
- **License**: Released under the open-source [MIT License](LICENSE).

---

<p align="center">
  <b>WeatherStream</b> • Engineered by <b>Chanakya Sree Harsha</b> • <i>A Cleaner, Healthier Tomorrow with Real-Time Data</i>
</p>
