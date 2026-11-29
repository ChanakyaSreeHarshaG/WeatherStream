# Cost Governance & Free-Tier Limitations

This document audits the operational quotas, resource footprints, rate limits, and financial boundaries of the WeatherStream platform.

---

## 1. Zero-Cost Budget Policy

**Total Approved Project Budget: \$0.00 USD.**

Under no circumstances should any code, service, or configuration incur financial charges. If a potential service or architectural component involves a cost or requires a credit card, engineering work on that component must halt immediately until explicit user approval is granted or a genuinely free alternative is identified.

---

## 2. External Services & Quota Audit

### 2.1 Open-Meteo Weather API
- **Cost**: \$0.00 (Free for non-commercial and research use).
- **Billing / Credit Card**: None required.
- **Daily Quota**: 10,000 calls per day per IP address.
- **Minute Quota**: 600 calls per minute.
- **Burst Limit**: Max 5,000 calls per hour.
- **Safeguard Implementation**:
  - The local ingestion worker will poll 10 representative global stations every 15 minutes.
  - Calculated consumption: $10 \times 4 \times 24 = 960$ calls/day ($\sim 9.6\%$ of the daily limit).
  - Exponential backoff kicks in if any HTTP 429 response is encountered.

### 2.2 OpenAQ API v3
- **Cost**: \$0.00 (Free community tier).
- **Billing / Credit Card**: None required.
- **Rate Limit**: 60 requests per minute.
- **Authentication**: Requires a free registered API key passed via the `X-API-Key` header.
- **Safeguard Implementation**:
  - Incremental polling will run at a throttle of 1 request every 2 seconds (30 requests/minute, well below the 60/min limit).
  - Historical backfill queries will be limited to 500 records per page.

### 2.3 National Weather Service (NOAA NWS) - Backup
- **Cost**: \$0.00 (Public domain US Government service).
- **Billing / Credit Card**: None required.
- **Rate Limit**: No fixed rate limit, requires custom `User-Agent` string with contact email.

---

## 3. Infrastructure & Compute Resource Footprints

To prevent resource exhaustion on the local workstation, container footprints and disk usage are capped:

| Component | Target Memory Footprint | Storage Policy | Free Alternative / Local Mode |
|---|---|---|---|
| **Python Pipeline Workers** | $< 250$ MB RAM | Temp files in `./data/tmp` | Standard Python process |
| **Local Kafka / Redpanda** | $< 1.0$ GB RAM | 7-day message retention; capped at 2 GB disk | Redpanda single-node container or local queue |
| **PostgreSQL Database** | $< 512$ MB RAM | Metadata & aggregates; vacuumed weekly | PostgreSQL 16 local Docker or SQLite fallback |
| **Parquet / Delta Storage** | Local Disk | Snappy-compressed Parquet ($\sim 50$ MB/month) | Local directory `./data/` |
| **Databricks Integration** | Free Community Edition | Ephemeral cluster / DBFS sync | Databricks Community Edition or local Spark/DuckDB |

---

## 4. Cost Escalation Avoidance Checklist

Before enabling any external integration:
- [x] Does the service offer a permanent free tier?
- [x] Can the service be used without entering credit card or billing details?
- [x] Is the daily API usage well below 20% of the provider's free ceiling?
- [x] Does the client implement rate limiting and backoff?
- [x] Is a local mocking / file-based fallback available for testing without internet access?
