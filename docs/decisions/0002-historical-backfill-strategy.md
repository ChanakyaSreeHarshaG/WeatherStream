# ADR 0002: Dual-Mode Ingestion Strategy (Historical Backfill & Live Incremental Polling)

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Data Pipeline Engineer (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
When standing up an environmental data lakehouse, streaming live telemetry alone leaves analytical marts and dashboards empty on day one. Historical baselines, moving averages (e.g. 24-hour mean $PM_{2.5}$), and seasonal correlations cannot be calculated without historical data. Conversely, relying solely on batch historical dumps prevents real-time alerting on toxic smog spikes or sudden weather shifts.

---

## 2. Decision
WeatherStream adopts a **hybrid ingestion architecture** combining:
1. **Historical Backfill (Batch Mode)**: Chunked historical reanalysis queries (via Open-Meteo `/v1/archive` and OpenAQ `/v3/sensors/{id}/hours`) to seed the lakehouse with baseline observations.
2. **Incremental Polling (Streaming Mode)**: Recurring sub-hourly polling (via Open-Meteo `/v1/forecast` and OpenAQ `/v3/locations/{id}/latest`) pushed to Kafka and landed to Bronze Parquet.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We implemented distinct client methods and execution paths for both historical batch backfill and live incremental streaming, unifying both through the common `BronzeEnvelope` contract.

### Question 2: Why was it necessary?
Real-time air quality index (AQI) calculations require previous 8-hour and 24-hour rolling averages. Without historical seeding, new stations cannot compute compliant AQI until 24 hours of live observations elapse.

### Question 3: What alternatives were considered?
1. *Live Streaming Only*: Simple, but leaves cold-start data gaps for the first 30–90 days.
2. *Static Historical Dumps (CSV import)*: Fast initial load, but lacks reproducibility, does not test the automated API connectors, and creates separate code paths.

### Question 4: Why was this approach selected?
Both Open-Meteo and OpenAQ v3 provide programmatic REST endpoints for both real-time observations and historical archives. Reusing the same async HTTP client infrastructure with parameterized time windows maximizes code reuse and ensures identical schema validation.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Eliminates cold-start problem.
  - Shared validation logic via Pydantic models.
  - Reproducible re-runs for arbitrary historical date ranges.
- **Disadvantages**:
  - Historical queries consume more API calls; requires strict token-bucket throttling to respect the 60 calls/min limit on OpenAQ.

### Question 6: What files, modules, schemas, or workflows are affected?
- `src/ingestion/clients/open_meteo_client.py` (`fetch_current_and_forecast` vs. `fetch_historical_backfill`).
- `src/ingestion/clients/openaq_client.py` (`fetch_latest_measurements` vs. `fetch_historical_sensor_hours`).
- `src/models/envelope.py` (`is_backfill` audit indicator).
- `src/ingestion/landing_writer.py` (partitioning by `date(utc_timestamp)`).

### Question 7: How does the implementation reflect this decision?
- `OpenMeteoClient` routes live calls to `https://api.open-meteo.com/v1/forecast` and historical queries to `https://archive-api.open-meteo.com/v1/archive`.
- `OpenAQClient` routes live telemetry to `/v3/locations/{id}/latest` and historical queries to `/v3/sensors/{id}/hours`.
- `BronzeLandingWriter` writes both streams to the same date-partitioned Parquet schema, allowing the downstream Silver layer to merge and deduplicate transparently.

### Question 8: What future limitations or consequences should we understand?
- Backfilling large multi-year date ranges must be chunked month-by-month to avoid memory spikes and API query timeouts.
- State watermarking in PostgreSQL (Phase 4) will be required to track completed backfill windows.
