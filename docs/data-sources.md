# Data Sources Specification & Registry

This document records the external data sources selected, evaluated, and utilized by the WeatherStream platform. Every data source must strictly adhere to the project's **\$0.00 zero-cost** requirement and **free-tier limitations**.

---

## 1. Data Sources Summary

| Source Name | Domain | Authentication | Pricing / Tier | Rate Limit | Official Documentation |
|---|---|---|---|---|---|
| **Open-Meteo** | Weather & Solar Radiation | None (Open access) | Free for non-commercial | 10,000 requests/day, 600/minute | [open-meteo.com](https://open-meteo.com/en/docs) |
| **OpenAQ v3** | Global Ambient Air Quality | Free API Key (`X-API-Key`) | Free Community Tier | 60 requests/minute | [openaq.org](https://docs.openaq.org/) |
| **NOAA NWS** (Backup) | US Meteorological Alerts & Grid | User-Agent Header | Public Domain ($0) | Reasonable non-abusive usage | [weather.gov/documentation](https://www.weather.gov/documentation/services-web-api) |

---

## 2. Source 1: Open-Meteo Weather API

### 2.1 Overview & Technical Value
Open-Meteo provides global weather forecast and historical reanalysis datasets from national weather services (DWD, NOAA, ECMWF). It requires **no API registration, no API key, and no credit card**, making it ideal for risk-free local testing and zero-cost data engineering.

### 2.2 Endpoints & Ingestion Methods
- **Historical Weather Endpoint**: `https://archive-api.open-meteo.com/v1/archive`
  - Ingestion Method: Batch backfill partitioned by station coordinate and month.
- **Current & Forecast Weather Endpoint**: `https://api.open-meteo.com/v1/forecast`
  - Ingestion Method: Incremental polling at 15-minute or 1-hour cadence.

### 2.3 Measured Weather Variables
- `temperature_2m`: Air temperature at 2 meters above ground ($^\circ C$).
- `relative_humidity_2m`: Relative humidity percentage ($0-100\%$).
- `dew_point_2m`: Dew point temperature ($^\circ C$).
- `apparent_temperature`: Perceived "feels like" temperature ($^\circ C$).
- `surface_pressure`: Atmospheric pressure at ground level ($hPa$).
- `precipitation`: Total precipitation (rain + snow water equivalent) ($mm$).
- `wind_speed_10m`: Wind speed at 10 meters ($km/h$ or $m/s$).
- `wind_direction_10m`: Wind direction in degrees ($0-360^\circ$).
- `direct_normal_irradiance`: Direct solar irradiance ($W/m^2$).

### 2.4 Quotas, Cost & Guardrails
- **Cost**: \$0.00.
- **Daily Quota**: 10,000 requests per day.
- **Per-Minute Limit**: 600 calls/minute.
- **Client Handling**: The ingestion client will implement a local request-rate limiter (max 2 calls/second) to stay well under rate limits.

---

## 3. Source 2: OpenAQ API v3

### 3.1 Overview & Technical Value
OpenAQ aggregates air quality measurements from governmental, research, and community monitoring networks across 150+ countries. It measures critical health-impacting particulate matter and gases.

### 3.2 Authentication & Access Requirement
- **Authentication**: Requires a free API Key passed via HTTP header:
  ```http
  X-API-Key: <OPENAQ_API_KEY>
  ```
- **Registration Process**: The user registers for a free account at [api.openaq.org](https://api.openaq.org/).
- **Credit Card**: **Not required**.
- **Storage**: The API key is stored locally in `.env` as `OPENAQ_API_KEY` and is never shared in chat.

### 3.3 Endpoints & Ingestion Methods
- **Locations & Stations**: `https://api.openaq.org/v3/locations`
  - Fetches sensor metadata, geographic coordinates, country, and monitored sensors.
- **Latest Measurements**: `https://api.openaq.org/v3/locations/{locations_id}/latest`
  - Polled incrementally for near real-time sensor updates.
- **Historical Measurements**: `https://api.openaq.org/v3/sensors/{sensors_id}/hours`
  - Ingests historical hourly aggregates for backfill.

### 3.4 Monitored Pollutants & Standard Units
- `pm25`: Fine Particulate Matter $<2.5\,\mu m$ ($\mu g/m^3$).
- `pm10`: Coarse Particulate Matter $<10\,\mu m$ ($\mu g/m^3$).
- `o3`: Ground-level Ozone ($ppm$ or $\mu g/m^3$).
- `no2`: Nitrogen Dioxide ($ppm$ or $\mu g/m^3$).
- `so2`: Sulfur Dioxide ($ppm$ or $\mu g/m^3$).
- `co`: Carbon Monoxide ($ppm$ or $mg/m^3$).

### 3.5 Quotas, Cost & Guardrails
- **Cost**: \$0.00.
- **Rate Limit**: 60 requests per minute on the free tier.
- **Client Handling**: The ingestion worker enforces an exponential backoff retry policy and throttles calls to 1 request per second.

---

## 4. Ingestion Workflow Comparison

| Strategy | Target | Trigger | State / Resumption Store |
|---|---|---|---|
| **Historical Backfill** | Open-Meteo Archive & OpenAQ Sensor Hours | On-demand / CLI command | PostgreSQL `ingestion_batch_control` table tracking date windows |
| **Incremental Stream** | Open-Meteo Forecast & OpenAQ Locations Latest | Cron / Scheduled Poller | PostgreSQL `pipeline_watermarks` table tracking `latest_event_utc` |
