# Changelog

All notable changes to the WeatherStream project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.9.2] - 2026-11-30

### Phase 8.2: Streamlit Cloud Production Deployment & Master Documentation Overhaul

- **Date**: 2026-11-30
- **Change Description**: Deployed WeatherStream dashboard to public production on Streamlit Community Cloud at `https://weatherstreamapi.streamlit.app/`; overhauled `README.md` into an enterprise portfolio showcase featuring live status badges, embedded high-resolution Bento-grid architecture diagrams (`weatherstream_architecture.png`), dashboard preview screenshots (`weatherstream_dashboard.png`), Medallion lifecycle explanations, technical trade-offs, and complete quickstart guides; added multi-stage non-root container `Dockerfile`; added comprehensive `docs/DEPLOYMENT_GUIDE.md`; added `docs/EVERYTHING_ABOUT_PROJECT.md` production and interview master guide.
- **Reason for Change**: Public cloud deployment and project documentation presentation for developer community, recruiters, and engineering reviews.
- **Files Created**:
  - `Dockerfile`
  - `docs/DEPLOYMENT_GUIDE.md`
  - `docs/EVERYTHING_ABOUT_PROJECT.md`
  - `docs/assets/weatherstream_architecture.png`
  - `docs/assets/weatherstream_dashboard.png`
  - `scripts/generate_social_assets.py`
- **Files Modified**:
  - `README.md`
  - `requirements.txt`
  - `.streamlit/config.toml`
  - `src/database/connection.py`
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Live public URL: [https://weatherstreamapi.streamlit.app/](https://weatherstreamapi.streamlit.app/)
  - Multi-stage Docker container runs on non-root `appuser` (UID 10001) with built-in HTTP healthchecks.
  - Fail-fast asyncpg database connection timeout set to 2.0s for immediate fallback during test runs and offline cloud modes.
- **Architectural & Runtime Impact**: Enables immediate public web access with zero cloud cost ($0.00) and automatic CI/CD redeployment on Git commits.

---

## [0.9.1] - 2026-11-30

### Phase 8.1: Dashboard Performance Optimization & Monthly Aggregation Clean-up

- **Date**: 2026-11-30
- **Change Description**: Optimized dashboard querying performance by migrating from heavy in-memory Python processing of 25,000+ raw mart rows to direct, sub-40ms PostgreSQL engine aggregations (`DATE_TRUNC` and `TO_CHAR`); cleaned up the 6-month time range view to group strictly by month (`Jun`, `Jul`, `Aug`, `Sep`, `Oct`, `Nov`), eliminating crowded daily barcode-like date ticks; added `CachedDashboardDataProvider` wrapping data fetching with `@st.cache_data(ttl=120)` for sub-millisecond page rerenders; fixed KPI metric card delta arrows and color polarity to dynamically match metric direction; expanded test suite to 58 automated tests passing with 100% success rate.
- **Reason for Change**: User feedback regarding dashboard interaction latency and overcrowded daily date labels when selecting the 6-month time window.
- **Files Created**:
  - `src/dashboard/data/cached_provider.py`
- **Files Modified**:
  - `src/dashboard/app.py`
  - `src/dashboard/data/live_provider.py`
  - `src/dashboard/data/demo_provider.py`
  - `src/dashboard/components/charts.py`
  - `src/dashboard/components/kpi_cards.py`
  - `tests/test_dashboard_providers.py`
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Direct SQL aggregation using `DATE_TRUNC('month', m.observation_hour_utc)` for 6-month view returns exactly 6 clean rows in ~30ms.
  - Category array ordering on Plotly `xaxis` prevents alphabetical sorting and preserves chronological progression from June to November.
  - Streamlit caching layer memoizes responses for 120 seconds, eliminating redundant database roundtrips.
- **Architectural & Runtime Impact**: Page rerender time reduced from ~4.2s to sub-millisecond cached rerenders, with initial query latency reduced from ~3.5s to <50ms.

---

## [0.9.0] - 2026-11-30

### Phase 8: Multi-Page Environmental Intelligence Dashboard (Streamlit & Plotly)

- **Date**: 2026-11-30
- **Change Description**: Built a professional, responsive, multi-page environmental intelligence dashboard adhering faithfully to the dark navy design language; integrated Plotly interactive charting with rolling 7-day averages; created 5 functional pages (Environmental Overview, Weather Analytics, Air Quality Analytics, City Comparison, and Pipeline Health); implemented dual-mode data provider architecture (Live PostgreSQL serving tier + deterministic synthetic demo data engine); added dynamic city, time-range, and aggregation filters; added one-click CSV export; authored ADR 0008; authored unit tests for data providers and chart builders; expanded test suite to 57 automated tests passing with 100% success rate.
- **Reason for Change**: Deliver an enterprise-grade visual analytics and operational intelligence interface matching the primary design reference while maintaining zero-cost ($0.00) budget boundaries and clean separation of concerns.
- **Files Created**:
  - `src/dashboard/config.py`
  - `src/dashboard/styles.py`
  - `src/dashboard/data/__init__.py`
  - `src/dashboard/data/base_provider.py`
  - `src/dashboard/data/demo_provider.py`
  - `src/dashboard/data/live_provider.py`
  - `src/dashboard/components/__init__.py`
  - `src/dashboard/components/sidebar.py`
  - `src/dashboard/components/top_bar.py`
  - `src/dashboard/components/kpi_cards.py`
  - `src/dashboard/components/charts.py`
  - `src/dashboard/components/pipeline_widget.py`
  - `src/dashboard/components/footer.py`
  - `src/dashboard/pages/__init__.py`
  - `src/dashboard/pages/overview.py`
  - `src/dashboard/pages/weather.py`
  - `src/dashboard/pages/air_quality.py`
  - `src/dashboard/pages/comparison.py`
  - `src/dashboard/pages/health.py`
  - `src/ingestion/historical_backfill.py`
  - `tests/test_dashboard_providers.py`
  - `tests/test_dashboard_components.py`
  - `docs/decisions/0008-plotly-streamlit-environmental-dashboard.md`
- **Files Modified**:
  - `src/dashboard/app.py`
  - `requirements.txt` (added `plotly>=5.20.0`)
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Deep dark navy palette (`#0b111e` canvas, `#131c31` cards, `#1e293b` borders) with domain-specific accent tokens (Amber for temperature, Sky Blue for humidity, Emerald Green for PM2.5).
  - Abstract `BaseDashboardDataProvider` powers both live Lakehouse PostgreSQL queries and realistic offline demo mode (`demo_provider.py`) with prominent `⚠️ DEMO DATA` status tags.
  - Interactive Plotly figures feature 7-day rolling averages, gradient area fills, dual-axis rainfall-humidity curves, and Pan-India geospatial scattergeo pins.
  - City Comparison page includes full tabular records with instant client-side search and UTF-8 CSV data export.
- **Architectural & Runtime Impact**: Modularizes the presentation layer into separate components, data providers, and page renderers, eliminating monolithic frontend code and enabling complete offline demonstration.
- **Tests Executed & Results**:
  - `pytest -v`:
    - 57 passed in 16.14s (100% pass rate).
- **User Action Required**: None.

---

## [0.8.0] - 2026-11-30

### Phase 7: GitHub Actions CI/CD Quality Gate, Databricks Community Edition Suite & Streamlit Dashboard

- **Date**: 2026-11-30
- **Change Description**: Configured automated GitHub Actions CI/CD pipeline (`.github/workflows/ci.yml`) with ephemeral PostgreSQL 16 service containers and automated coverage gate (>80%); authored Databricks Gold-to-PostgreSQL JDBC notebook (`03_gold_to_postgresql_serving.py`) and Delta Lake `OPTIMIZE ZORDER BY` operations; authored zero-cost step-by-step Databricks Community Edition operations guide (`docs/databricks-guide.md`); built interactive real-time operational monitoring dashboard (`src/dashboard/app.py` & `src/dashboard/data_loader.py`); authored ADR 0007; authored unit tests for dashboard data loader; expanded test suite to 48 automated tests passing with 86% overall code coverage.
- **Reason for Change**: Fulfill Phase 7 to guarantee software delivery quality through continuous integration, empower users with an interactive real-time operational monitor, and provide complete enterprise Databricks execution documentation while maintaining a strict $0.00 zero-cost budget.
- **Files Created**:
  - `.github/workflows/ci.yml`
  - `notebooks/databricks/03_gold_to_postgresql_serving.py`
  - `docs/databricks-guide.md`
  - `docs/decisions/0007-ci-cd-and-databricks-lakehouse-integration.md`
  - `src/dashboard/__init__.py`
  - `src/dashboard/data_loader.py`
  - `src/dashboard/app.py`
  - `tests/unit/test_dashboard.py`
- **Files Modified**:
  - `requirements.txt` (added `streamlit>=1.35.0`)
  - `tests/integration/test_pipeline_runner.py` (added socket-based Kafka reachability check for headless CI environments)
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
  - `README.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - CI workflow executes Ruff linter and pytest with `--cov-fail-under=80` against an ephemeral PostgreSQL service container on push and pull requests.
  - Interactive Streamlit dashboard provides KPI cards (Active Stations, Latest AQI, Dominant Pollutant, Pairing Distance), geospatial station mapping, criteria pollutant breakdowns, wind-particulate dispersion scatter plots, and relational table browsers.
  - Databricks Community Edition guide enables zero-cost replication of the entire Medallion Lakehouse on a 15.3 GB RAM single-node Spark driver node.
- **Architectural & Runtime Impact**: Establishes continuous delivery quality control and real-time operational visibility into lakehouse telemetry.
- **Tests Executed & Results**:
  - `pytest -v --cov=src`:
    - 48 passed in 15.02s (100% pass rate, 86% overall code coverage).
- **User Action Required**: None.

---

## [0.7.0] - 2026-11-30

### Phase 6: Relational Serving Tier, Operational Synchronizer & PostgreSQL Lakehouse Integration

- **Date**: 2026-11-30
- **Change Description**: Deployed lightweight local PostgreSQL 16 Alpine container via Docker Compose; authored relational serving schema (`src/database/schema.sql`); authored asynchronous connection manager with connection pooling (`src/database/connection.py`); authored schema migration runner (`src/database/migrations.py`); authored idempotent lakehouse synchronizer (`src/database/sync_service.py`) supporting atomic upsert batches and ingestion watermarks; authored operational query service (`src/database/queries.py`); authored ADR 0006; enhanced OpenAQ client to automatically enrich live sensor parameters from the sensor registry; authored full lakehouse pipeline runner orchestrating all 7 stages from API to Kafka, Bronze, Silver, Gold, and PostgreSQL; expanded test suite to 45 automated tests with 93% overall coverage.
- **Reason for Change**: Fulfill Phase 6 by providing a production-grade relational serving tier for operational dashboarding, low-latency point queries, transactional pipeline watermark tracking, and quarantined error audit logging without violating the zero-cost budget constraint ($0.00).
- **Files Created**:
  - `src/database/__init__.py`
  - `src/database/connection.py`
  - `src/database/migrations.py`
  - `src/database/queries.py`
  - `src/database/schema.sql`
  - `src/database/sync_service.py`
  - `docs/decisions/0006-relational-serving-tier.md`
  - `tests/unit/test_database.py`
  - `tests/integration/test_pipeline_runner.py`
- **Files Modified**:
  - `docker-compose.yml` (added `postgres:16-alpine` service with healthcheck on port 5432)
  - `requirements.txt` (added `asyncpg>=0.29.0`)
  - `src/models/openaq_schema.py` (supported `Union[int, str]` for pagination `found` and optional parameter in measurement items)
  - `src/ingestion/clients/openaq_client.py` (added automated sensor registry parameter enrichment for `/latest` endpoints)
  - `src/transformers/silver_cleaner.py` (enhanced timestamp normalization supporting `datetime` objects and direct ISO timestamps)
  - `src/streaming/pipeline_runner.py` (orchestrates complete 7-stage end-to-end lakehouse-to-relational lifecycle)
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - PostgreSQL 16 Alpine container runs alongside KRaft Kafka in `docker-compose.yml`, consuming ~60 MB RAM with zero external cloud dependencies ($0.00).
  - Schema defines 4 tables: `monitoring_stations`, `pipeline_watermarks`, `gold_station_hourly_mart`, and `pipeline_dead_letter_records`.
  - `DatabaseSyncService` uses PostgreSQL `ON CONFLICT (...) DO UPDATE` for zero-duplication batch upserts.
  - End-to-end integration verified: Munich station telemetry (Open-Meteo + OpenAQ Location 2669) ingested, published to Kafka, landed to Bronze Parquet, cleansed to Silver Parquet, joined to Gold Mart (matched within 0.03 km distance), synced to PostgreSQL, and queried with sub-millisecond response.
- **Architectural & Runtime Impact**: Bridges analytical lakehouse storage (Parquet/Delta) and operational client consumption (PostgreSQL).
- **Tests Executed & Results**:
  - `pytest -v --cov=src`:
    - 45 passed in 6.13s (100% pass rate, 93% overall code coverage).
- **User Action Required**: None.

---

## [0.6.0] - 2026-11-30

### Phase 5: Medallion Lakehouse Gold Layer & Spatio-Temporal Analytics

- **Date**: 2026-11-30
- **Change Description**: Implemented Haversine great-circle spatial nearest-neighbor matching (`SpatialJoiner`), US EPA regulatory Air Quality Index calculation engine (`AQICalculator`), Gold analytical mart generator (`GoldAggregator`), enterprise Databricks PySpark Gold notebook (`02_silver_to_gold_marts.py`), and ADR 0005.
- **Reason for Change**: Fulfill Phase 5 to deliver business-ready spatio-temporal joins linking meteorology to air quality sensors, compute regulatory health indexes, and land curated Gold analytical marts.
- **Files Created**:
  - `src/transformers/spatial_joiner.py`
  - `src/transformers/aqi_calculator.py`
  - `src/transformers/gold_aggregator.py`
  - `notebooks/databricks/02_silver_to_gold_marts.py`
  - `tests/unit/test_gold_analytics.py`
  - `docs/decisions/0005-gold-spatiotemporal-mart-strategy.md`
- **Files Modified**:
  - `src/transformers/__init__.py`
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Built `SpatialJoiner` using the Haversine great-circle formula to calculate terrestrial distances and match each air quality station to its closest meteorological station within a 50 km radius.
  - Built `AQICalculator` implementing official US EPA piecewise linear interpolation for $PM_{2.5}, PM_{10}, O_3, NO_2, SO_2, CO$, determining the composite AQI, dominant pollutant, and health advisory category (`Good`, `Moderate`, `Unhealthy`, `Hazardous`).
  - Built `GoldAggregator` uniting Silver weather observations and air quality measurements into hourly aggregated rows, saving Snappy-compressed Parquet tables under `data/gold/hourly_mart/`.
  - Authored Databricks PySpark Gold notebook (`02_silver_to_gold_marts.py`) implementing distributed spatial cross joins, hourly pivoting, and Delta Lake `MERGE INTO`.
  - Authored ADR 0005 evaluating the Gold layer architecture against all 8 mandated questions.
- **Architectural & Runtime Impact**: Establishes the Gold Layer. Delivers unified, query-ready environmental health datasets.
- **Tests Executed & Results**:
  - `.\.venv\Scripts\pytest.exe -v --cov=src`:
    - 39 passed in 2.70s (100% pass rate, 83% overall code coverage).
- **User Action Required**: None.

---

## [0.5.0] - 2026-11-30

### Phase 4: Medallion Lakehouse Silver Layer & Databricks PySpark Architecture

- **Date**: 2026-11-30
- **Change Description**: Implemented Silver layer transformation engine (`SilverDataCleaner`) with Gate 2 physics validation, Ideal Gas Law unit standardization, and optical baseline drift clamping; authored production-ready Databricks PySpark & Delta Lake notebook (`01_bronze_to_silver_lakehouse.py`) featuring Delta `MERGE INTO` upserts; authored ADR 0004.
- **Reason for Change**: Fulfill Phase 4 to clean, harmonize, and deduplicate raw Bronze data into enterprise-standard Silver Lakehouse tables across both local Parquet and Databricks Delta Lake engines.
- **Files Created**:
  - `src/transformers/__init__.py`
  - `src/transformers/silver_cleaner.py`
  - `notebooks/databricks/01_bronze_to_silver_lakehouse.py`
  - `tests/unit/test_silver_cleaner.py`
  - `docs/decisions/0004-silver-harmonization-strategy.md`
- **Files Modified**:
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Implemented `SilverDataCleaner` with deterministic SHA-256 primary key generation (`observation_id` and `measurement_id`).
  - Enforced Gate 2 physics constraints: temperature outlier checks (-60°C to +60°C), relative humidity clamping (0.0% to 100.0%), and wind speed standardization from km/h to m/s.
  - Built molecular weight conversion for atmospheric gases ($O_3, NO_2, SO_2, CO$) using the Ideal Gas Law formula.
  - Implemented sensor baseline drift calibration for optical particulate matter sensors (clamping minor negative drift between $-5.0$ and $0.0\,\mu g/m^3$ to $0.0$).
  - Authored Databricks PySpark Delta Lake notebook demonstrating structured streaming/Auto Loader, column unpacking, and Delta Lake ACID `MERGE INTO` statement.
  - Authored ADR 0004 documenting dual-execution strategy.
- **Architectural & Runtime Impact**: Establishes the Silver Layer. Raw Bronze records are successfully cleaned, standardized, and persisted as date-partitioned Silver Parquet tables.
- **Tests Executed & Results**:
  - `.\.venv\Scripts\pytest.exe -v --cov=src`:
    - 33 passed in 2.83s (100% pass rate, 80% overall code coverage).
  - Real data transformation execution: Cleaned live Berlin weather observations from Bronze into Silver Parquet, verified with Polars.
- **User Action Required**:
  - Review Phase 5 Databricks Community Edition connection & Gold Layer analytics proposal.

---

## [0.4.0] - 2026-11-30

### Phase 3: Apache Kafka (KRaft Mode) Streaming Tier & End-to-End Pipeline

- **Date**: 2026-11-30
- **Change Description**: Deployed local single-node Apache Kafka 3.8.0 broker in KRaft mode via `docker-compose.yml`, initialized messaging topics, implemented asynchronous producer and consumer streaming pipelines with `aiokafka`, implemented end-to-end streaming runner, and authored ADR 0003.
- **Reason for Change**: Decouple API ingestion workers from analytical lakehouse storage, absorb burst backpressure, and enable resilient at-least-once streaming delivery.
- **Files Created**:
  - `docker-compose.yml`
  - `src/streaming/__init__.py`
  - `src/streaming/config.py`
  - `src/streaming/producer.py`
  - `src/streaming/consumer.py`
  - `src/streaming/pipeline_runner.py`
  - `tests/unit/test_streaming.py`
  - `docs/decisions/0003-kafka-integration.md`
- **Files Modified**:
  - `.gitignore`
  - `requirements.txt`
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Configured KRaft mode (zero ZooKeeper dependency) running in a single Docker container on port 9092, consuming $<500$ MB RAM at $0.00 cost.
  - Initialized partitioned Kafka topics: `weather.raw.stream` (3 partitions), `airquality.raw.stream` (3 partitions), and `system.dlq` (1 partition).
  - Built `WeatherStreamKafkaProducer` with GZIP compression, `acks=all`, idempotent publishing, and station key partitioning (`key=station_id`).
  - Built `WeatherStreamKafkaConsumer` with manual offset commit (`enable_auto_commit=False`) after confirmed disk landing to prevent data loss.
  - Implemented `pipeline_runner.py` orchestrating live ingestion, Kafka event publishing, stream consumption, and Snappy Parquet file landing.
  - Authored ADR 0003 evaluating Kafka architecture against all 8 required criteria.
- **Architectural & Runtime Impact**: Enables real-time pub/sub event streaming decoupling ingestion from storage.
- **Tests Executed & Results**:
  - `.\.venv\Scripts\pytest.exe -v --cov=src`:
    - 27 passed in 2.58s (100% pass rate, 86% overall coverage).
  - Live pipeline run (`python -m src.streaming.pipeline_runner`):
    - Fetched live weather for Berlin (-1.1°C) & live air quality.
    - Published to Kafka partitions.
    - Consumed and landed 2 events to date-partitioned Parquet files on local disk.
    - Offset committed successfully.
- **User Action Required**: None.

---

## [0.3.0] - 2026-11-30

### Phase 2: Ingestion Engine, Rate Limiters & Bronze Parquet Landing

- **Date**: 2026-11-30
- **Change Description**: Implemented asynchronous Token Bucket rate limiting, resilient HTTP base client with exponential backoff and HTTP 429 recovery, dedicated Open-Meteo and OpenAQ v3 clients supporting both live forecast and historical backfill, Bronze layer date-partitioned Parquet landing writer, and ADR 0002.
- **Reason for Change**: Fulfill Phase 2 to provide complete, rate-safe data ingestion capabilities before coupling to the Apache Kafka event broker.
- **Files Created**:
  - `src/ingestion/__init__.py`
  - `src/ingestion/rate_limiter.py`
  - `src/ingestion/clients/__init__.py`
  - `src/ingestion/clients/base_client.py`
  - `src/ingestion/clients/open_meteo_client.py`
  - `src/ingestion/clients/openaq_client.py`
  - `src/ingestion/landing_writer.py`
  - `tests/unit/test_rate_limiter.py`
  - `tests/unit/test_landing_writer.py`
  - `tests/integration/test_clients.py`
  - `docs/decisions/0002-historical-backfill-strategy.md`
- **Files Modified**:
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Built `AsyncTokenBucketRateLimiter` with thread-safe `asyncio.Lock` and monotonic clock tracking to cap OpenAQ calls at 45 req/min (well below the 60/min limit) and Open-Meteo at 120 req/min.
  - Implemented `BaseAPIClient` with `httpx.AsyncClient` connection pooling, exponential backoff with jitter on 5xx errors, and parsing of `Retry-After` on HTTP 429.
  - Implemented `OpenMeteoClient` with dual endpoints (`/v1/forecast` and `/v1/archive`).
  - Implemented `OpenAQClient` with authenticated calls via `X-API-Key` for `/v3/locations`, `/v3/locations/{id}/latest`, and `/v3/sensors/{id}/hours`.
  - Implemented `BronzeLandingWriter` using `pyarrow` to persist Snappy-compressed Parquet files partitioned by `source={source_name}/date={YYYY-MM-DD}/`.
  - Authored ADR 0002 evaluating historical vs. live dual-mode ingestion against all 8 architectural questions.
- **Architectural & Runtime Impact**: Establishes the full data ingestion layer and local Bronze storage engine. Payloads can be ingested locally and persisted without external cloud dependencies.
- **Tests Executed & Results**:
  - `.\.venv\Scripts\pytest.exe -v --cov=src`:
    - 21 tests passed in 7.87s (100% pass rate).
    - Overall code coverage: 89% (Open-Meteo Client: 100%, Landing Writer: 100%, Rate Limiter: 97%, OpenAQ Client: 97%).
- **User Action Required**:
  - Review Phase 3 proposal for Apache Kafka streaming tier initialization.

---

## [0.2.0] - 2026-11-30

### Phase 1: Local Environment, Dependencies & Offline Data Contracts

- **Date**: 2026-11-30
- **Change Description**: Configured local Python virtual environment, authored `requirements.txt`, implemented Bronze audit envelope and Pydantic schema models for Open-Meteo and OpenAQ v3, authored offline test fixtures, and built contract test suite. Synchronized initial documentation baseline to GitHub remote.
- **Reason for Change**: Execute Phase 1 per user approval to validate upstream API schemas and physical boundary constraints offline prior to building network connectors or streaming brokers.
- **Files Created**:
  - `requirements.txt`
  - `pytest.ini`
  - `src/__init__.py`
  - `src/models/__init__.py`
  - `src/models/envelope.py`
  - `src/models/open_meteo_schema.py`
  - `src/models/openaq_schema.py`
  - `tests/__init__.py`
  - `tests/fixtures/open_meteo/forecast_sample.json`
  - `tests/fixtures/openaq/locations_sample.json`
  - `tests/fixtures/openaq/measurements_sample.json`
  - `tests/contract/test_open_meteo_contract.py`
  - `tests/contract/test_openaq_contract.py`
- **Files Modified**:
  - `CHANGELOG.md`
  - `docs/implementation-log.md`
- **Files Removed**: None
- **Important Implementation Details**:
  - Pushed initial 3 documentation baseline commits (`42b5ad0`, `e020993`, `460475a`) to remote `origin/main` following user authorization.
  - Initialized isolated `.venv` with `pydantic>=2.7`, `httpx>=0.27`, `polars>=0.20`, `pyarrow>=15.0`, `duckdb>=0.10`, `pytest>=8.0`, `respx>=0.21`.
  - Implemented `BronzeEnvelope` wrapping raw API payloads with immutable audit metadata (`payload_id`, `source_name`, `endpoint_url`, `ingested_at_utc`, `station_id`, coordinates).
  - Implemented `OpenMeteoForecastResponse` and `OpenMeteoCurrent` with meteorological boundary validation (-60°C to +60°C temperature, 0-100% humidity, non-negative wind speed and precipitation).
  - Implemented `OpenAQLocationsResponse` and `OpenAQMeasurementsResponse` with physical plausibility checks per pollutant.
  - Implemented offline mocking using `respx` to test simulated HTTP round-trips without issuing live external traffic.
- **Architectural & Runtime Impact**: Establishes Gate 1 (Pre-Ingestion Contract Validation). All raw payloads must satisfy these Pydantic schemas before persisting to Bronze or publishing to Kafka.
- **Tests Executed & Results**:
  - `.\.venv\Scripts\pytest.exe -v --cov=src`:
    - 9 tests passed in 0.18s (100% pass rate).
    - Code coverage on `src/models/`: 86%.
- **User Action Required**:
  - Review Phase 2 Ingestion Engine proposal and Kafka initialization roadmap.

---

## [0.1.0] - 2026-11-30

### Initial Baseline & Governance Setup

- **Date**: 2026-11-30
- **Change Description**: Initialized local Git repository, created security configurations, established project governance rules, and authored complete mandatory documentation framework.
- **Reason for Change**: Comply with mandatory user control, zero-cost guardrails, and synchronous documentation directives before starting system implementation.
- **Files Created**:
  - `rules.md`
  - `architecture.md`
  - `README.md`
  - `CHANGELOG.md`
  - `.gitignore`
  - `.env.example`
  - `docs/implementation-log.md`
  - `docs/data-sources.md`
  - `docs/data-dictionary.md`
  - `docs/data-quality.md`
  - `docs/runbook.md`
  - `docs/testing.md`
  - `docs/cost-and-limitations.md`
  - `docs/decisions/0001-project-governance-and-architecture-baseline.md`
- **Files Modified**: None
- **Files Removed**: None
- **Important Implementation Details**:
  - Initialized local Git repository tracking `main` branch.
  - Linked remote origin to `https://github.com/ChanakyaSreeHarshaG/WeatherStream.git` without pushing (awaiting user command).
  - Configured comprehensive `.gitignore` protecting secrets, `.env`, credentials, local data landings, and build caches.
  - Formulated `.env.example` with free-tier external configurations.
  - Encapsulated the 9-step external access approval protocol and $0 cost boundaries into `rules.md`.
- **Architectural & Runtime Impact**: Establishes the foundational governance and design baseline for the Medallion Lakehouse platform. No runtime processes or network services were initiated.
- **Tests Executed & Results**:
  - `git --version`: `git version 2.56.1.windows.1` (Pass)
  - `python --version`: `Python 3.15.2` (Pass)
  - `docker --version`: `Docker version 29.9.3` (Pass, detected but idle per user approval rules)
  - `openaq v3 auth check`: Tested against `https://api.openaq.org/v3/locations?limit=1` with configured key: HTTP 200 Success (Location: NMA - Nima) (Pass)
  - `git status`: Verified working directory cleanliness and `.env` exclusion.
- **User Action Required**:
  - Review `rules.md`, `architecture.md`, and `docs/decisions/0001-project-governance-and-architecture-baseline.md`.
  - Review Phase 1 implementation proposal and provide approval to proceed with external data source configuration.
