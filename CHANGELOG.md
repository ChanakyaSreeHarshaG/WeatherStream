# Changelog

All notable changes to the WeatherStream project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
