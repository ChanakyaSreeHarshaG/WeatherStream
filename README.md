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
│   └── decisions/                  # Architecture Decision Records (ADRs)
│       └── 0001-project-governance-and-architecture-baseline.md
├── src/                            # Application source code (ingestion, streaming, models)
├── tests/                          # Automated test suites
└── scripts/                        # Utility scripts and health checks
```

---

## 5. Quick Start (Local Setup)

### Prerequisites
- Python 3.11+ (Python 3.15 installed locally)
- Git 2.50+
- Optional (Requires User Approval before launching): Docker Desktop for local Kafka/Postgres

### Step 1: Clone or Navigate to the Workspace
```bash
git clone https://github.com/ChanakyaSreeHarshaG/WeatherStream.git
cd WeatherStream
```

### Step 2: Configure Environment Variables
Create your local `.env` from the provided template:
```bash
cp .env.example .env
```
*Note: Never paste API keys into chat or commit `.env` to Git.*

---

## 6. Zero-Cost & Security Guardrails

WeatherStream is engineered to run at **\$0.00 cost** during all development stages. All proposed external connections follow the mandatory 9-step user approval process defined in [rules.md](rules.md).
