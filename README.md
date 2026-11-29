# WeatherStream 🌤️📊

> **Production-grade Real-Time & Historical Weather and Air Quality Data Engineering Lakehouse Platform.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.15+](https://img.shields.io/badge/python-3.15+-blue.svg)](https://www.python.org/downloads/)
[![Architecture: Medallion](https://img.shields.io/badge/Architecture-Medallion%20(Bronze%2FSilver%2FGold)-brightgreen.svg)]()
[![Cost: $0 Free Tier](https://img.shields.io/badge/Cost-%240%20Free%20Tier-success.svg)]()
[![Repository](https://img.shields.io/badge/GitHub-WeatherStream-181717.svg?logo=github)](https://github.com/ChanakyaSreeHarshaG/WeatherStream/tree/main)

---

## 1. Project Overview

**WeatherStream** is an end-to-end data engineering platform designed to ingest, stream, clean, harmonize, and analyze multi-source environmental and meteorological data.

It bridges the gap between raw, distributed sensor telemetry (weather dynamics and global atmospheric pollutants) and high-value analytical marts using a **Medallion Lakehouse Architecture**:
- **Bronze**: High-throughput ingestion of raw events via **Apache Kafka** into partitioned raw storage.
- **Silver**: Cleansed, typed, harmonized, and quality-validated records with standardized units and timestamps.
- **Gold**: Spatio-temporally aggregated analytical datasets, Air Quality Index (AQI/AQHI) models, and weather-pollution correlation metrics.
- **Relational Serving Layer**: **PostgreSQL** for ingestion watermarks, pipeline metadata, and transactional serving.
- **Lakehouse & Analytics**: File landing in Parquet / Delta formats with **Databricks** interoperability.

---

## 2. Documentation Directory

This project maintains strict synchronous documentation. Every developer and AI assistant must follow [rules.md](rules.md).

| Document | Description | Link |
|---|---|---|
| **Operating Rules** | Core engineering governance, approval gates, and protocols | [rules.md](rules.md) |
| **System Architecture** | Authoritative architecture blueprint and component specs | [architecture.md](architecture.md) |
| **Changelog** | Chronological record of all updates and test verifications | [CHANGELOG.md](CHANGELOG.md) |
| **Implementation Log** | In-depth engineering log explaining the *why* and *how* | [docs/implementation-log.md](docs/implementation-log.md) |
| **Data Sources** | API specs, free-tier quotas, and endpoints (OpenAQ, Open-Meteo) | [docs/data-sources.md](docs/data-sources.md) |
| **Data Dictionary** | Detailed schema specifications across Bronze, Silver, Gold | [docs/data-dictionary.md](docs/data-dictionary.md) |
| **Data Quality** | Quality gates, validation thresholds, and DLQ handling | [docs/data-quality.md](docs/data-quality.md) |
| **Operational Runbook** | Service startup, health checks, and troubleshooting | [docs/runbook.md](docs/runbook.md) |
| **Databricks Guide** | Zero-cost setup & PySpark Delta Lake execution on Databricks Community Edition | [docs/databricks-guide.md](docs/databricks-guide.md) |
| **Testing Strategy** | Unit, contract, integration, and E2E verification suites | [docs/testing.md](docs/testing.md) |
| **Cost & Limitations** | $0 cost budget, rate limits, and resource footprints | [docs/cost-and-limitations.md](docs/cost-and-limitations.md) |
| **Decisions (ADRs)** | Architectural Decision Records with sequential numbering | [docs/decisions/](docs/decisions/) |

---

## 3. Architecture at a Glance

```mermaid
flowchart LR
    A["External APIs<br/>(Open-Meteo, OpenAQ)"] --> B["Ingestion Engine<br/>(Backfill & Incremental)"]
    B --> C["Apache Kafka<br/>(Raw Event Streams)"]
    C --> D[("Bronze Layer<br/>Raw Parquet / JSON")]
    D --> E[("Silver Layer<br/>Cleansed Delta / Parquet")]
    E --> F[("Gold Layer<br/>Analytical Marts & AQI")]
    
    B <--> G[("PostgreSQL<br/>Watermarks & Metadata")]
    E --> G
    F --> H["Databricks / Analytics"]
```

---

## 4. Repository Structure

```text
WeatherStream/
├── .gitignore                      # Git exclusion rules (secrets, venvs, data)
├── .env.example                    # Environment variable configuration template
├── README.md                       # Project landing page & documentation index
├── rules.md                        # Mandatory engineering governance
├── architecture.md                 # System architecture specification
├── CHANGELOG.md                    # Project changelog (Keep a Changelog standard)
├── docs/
│   ├── implementation-log.md       # Chronological engineering log
│   ├── data-sources.md             # External API contracts & rate limits
│   ├── data-dictionary.md          # Schemas across Bronze, Silver, Gold
│   ├── data-quality.md             # Quality gates & boundary validations
│   ├── runbook.md                  # Operational runbook & failure recovery
│   ├── testing.md                  # Testing framework & protocols
│   ├── cost-and-limitations.md     # Quota tracking & zero-cost controls
│   └── decisions/                  # Architecture Decision Records (ADRs 0001-0006)
├── notebooks/                      # Databricks PySpark & Delta Lake notebooks
├── src/
│   ├── dashboard/                  # Streamlit real-time operational monitor & data loader
│   ├── database/                   # PostgreSQL schema, migrations, connection pool & sync
│   ├── ingestion/                  # Token bucket rate limiters, HTTP clients & Bronze writer
│   ├── models/                     # Pydantic v2 schemas & Bronze audit envelopes
│   ├── streaming/                  # Apache Kafka producers, consumers & pipeline runner
│   └── transformers/               # Silver cleaner, Haversine joiner & EPA AQI calculator
├── tests/                          # 48 automated tests (86% code coverage)
└── docker-compose.yml              # Local Apache Kafka (KRaft) & PostgreSQL 16 Alpine
```

---

## 5. Quick Start (Local Setup)

### Prerequisites
- Python 3.11+ (Python 3.15 installed locally)
- Docker Desktop (for local Kafka and PostgreSQL containers)
- Git 2.50+

### Step 1: Start Message Broker & Relational Serving Containers
```bash
docker compose up -d
```
Verifies healthy status:
- Apache Kafka 3.8.0 (KRaft mode, port 9092)
- PostgreSQL 16 Alpine (port 5432)

### Step 2: Install Virtual Environment & Dependencies
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Run the Full End-to-End Pipeline
Executes all 7 stages (Ingestion -> Kafka -> Bronze -> Silver -> Gold Mart -> PostgreSQL Sync -> Analytics):
```bash
python -m src.streaming.pipeline_runner
```

### Step 4: Launch the Real-Time Streamlit Dashboard
```bash
streamlit run src/dashboard/app.py
```
Opens interactive operational monitoring UI at `http://localhost:8501`.

### Step 5: Run Automated Tests & Code Coverage
```bash
pytest -v --cov=src
```
Verified result: **48 passed in ~15s (86% overall code coverage)**.

---

## 6. Zero-Cost & Security Guardrails

WeatherStream is engineered to run at **\$0.00 cost** during all development stages. All proposed external connections follow the mandatory 9-step user approval process defined in [rules.md](rules.md).
