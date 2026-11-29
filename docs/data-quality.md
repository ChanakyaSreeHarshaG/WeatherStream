# Data Quality & Governance Framework

This document specifies the data quality gates, physical validation thresholds, anomaly detection rules, and quarantine policies enforced throughout the WeatherStream pipeline.

---

## 1. Quality Gate Architecture

WeatherStream enforces quality checks at three defensive perimeters:

```mermaid
flowchart LR
    A["Raw API Ingestion"] -->|"Gate 1: Contract Validation"| B["Bronze Layer"]
    B -->|"Gate 2: Physics & Cleanliness Checks"| C["Silver Layer"]
    C -->|"Gate 3: Completeness & Aggregation Rules"| D["Gold Layer"]
    
    B -.->|"Malformed Payload"| DLQ["Dead Letter Queue (DLQ)"]
    C -.->|"Physical Outliers"| AnomalyLog["PostgreSQL Anomaly Registry"]
```

---

## 2. Gate 1: Pre-Ingestion Contract Validation (Bronze Entry)

Before an incoming JSON payload is accepted into Kafka or Bronze storage, it must pass Pydantic schema validation:

1. **Mandatory Audit Fields**: Every record must contain:
   - Non-empty `source_name`.
   - Valid ISO 8601 UTC timestamp.
   - Non-null geographic latitude ($-90.0 \le lat \le 90.0$).
   - Non-null geographic longitude ($-180.0 \le lon \le 180.0$).
2. **Payload Completeness**: Payload cannot be an empty dictionary or array.
3. **Quarantine Action**: Records failing Gate 1 are published to the Kafka `system.dlq` topic and logged in PostgreSQL `pipeline_dead_letter_records` with error details.

---

## 3. Gate 2: Physical Plausibility & Cleaning Rules (Silver Entry)

Environmental sensor readings must adhere to terrestrial meteorological and environmental physics:

### 3.1 Meteorological Plausibility Thresholds

| Metric | Permissible Range | Remediation Policy |
|---|---|---|
| **Ambient Temperature** | $-60.0^\circ C \le T \le 60.0^\circ C$ | Reject row to anomaly log if exceeded |
| **Relative Humidity** | $0.0\% \le RH \le 100.0\%$ | Clamp values between $99.9-100.1\%$ to $100\%$; reject outside |
| **Atmospheric Pressure** | $850.0\,hPa \le P \le 1085.0\,hPa$ | Flag as `SUSPICIOUS_PRESSURE` if outside |
| **Wind Speed** | $0.0\,m/s \le V_{wind} \le 120.0\,m/s$ | Values $<0$ set to $0$; $>120$ rejected |
| **Wind Direction** | $0.0^\circ \le \theta \le 360.0^\circ$ | Modulo 360 applied |
| **Precipitation** | $0.0\,mm \le P_{precip} \le 500.0\,mm/hr$ | Values $<0$ set to $0$; extreme values quarantined |
| **Solar Irradiance** | $0.0 \le I \le 1400.0\,W/m^2$ | Values $<0$ clamped to $0$; night values verified |

### 3.2 Air Quality Plausibility Thresholds

| Pollutant | Plausible Range | Units | Remediation Policy |
|---|---|---|---|
| **$PM_{2.5}$** | $0.0 \le PM_{2.5} \le 1000.0$ | $\mu g/m^3$ | Negative values $< -5$ rejected; between $-5$ and $0$ normalized to $0$ (sensor baseline drift) |
| **$PM_{10}$** | $0.0 \le PM_{10} \le 2000.0$ | $\mu g/m^3$ | Must be $\ge PM_{2.5}$ if co-located; flagged if $PM_{2.5} > PM_{10} + 5$ |
| **$O_3$ (Ozone)** | $0.0 \le O_3 \le 600.0$ | $\mu g/m^3$ | Negative readings corrected to $0$; $>600$ quarantined |
| **$NO_2$** | $0.0 \le NO_2 \le 1000.0$ | $\mu g/m^3$ | Standardized from $ppm$ where applicable |
| **$SO_2$** | $0.0 \le SO_2 \le 1500.0$ | $\mu g/m^3$ | Extreme peaks checked against industrial station flags |
| **$CO$** | $0.0 \le CO \le 100.0$ | $mg/m^3$ | Standardized to $mg/m^3$ |

---

## 4. Gate 3: Deduplication & Idempotency Rules

1. **Deterministic Primary Key Generation**:
   - Weather Observation ID: `sha256(station_id + ":" + observation_timestamp_utc)`
   - Air Quality Measurement ID: `sha256(station_id + ":" + parameter_name + ":" + measurement_timestamp_utc)`
2. **Deduplication Strategy**:
   - If a duplicate key arrives with identical values: Silently drop / ignore.
   - If a duplicate key arrives with updated sensor value: Maintain late-arriving revision with updated `created_at_utc`.

---

## 5. Dead Letter Queue & Remediation Runbook

When a record is routed to `system.dlq`:
1. The record is serialized with metadata:
   - `error_type` (e.g., `SCHEMA_VALIDATION_ERROR`, `VALUE_OUT_OF_BOUNDS`, `JSON_DECODE_ERROR`).
   - `error_message`.
   - `source_timestamp`.
   - `raw_message_payload`.
2. Operational query in PostgreSQL:
   ```sql
   SELECT error_type, count(*) 
   FROM pipeline_dead_letter_records 
   WHERE created_at_utc > NOW() - INTERVAL '24 hours'
   GROUP BY error_type;
   ```
3. Once the root cause is resolved (e.g. upstream API schema change), an idempotent re-drive script can replay messages from `pipeline_dead_letter_records` into the Silver pipeline.
