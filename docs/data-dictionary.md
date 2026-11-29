# Data Dictionary

This document specifies the schemas, data types, nullability rules, and domain definitions for all entities across the **Bronze**, **Silver**, and **Gold** layers of the WeatherStream Lakehouse platform.

---

## 1. Bronze Layer (Raw Ingestion Schemas)

The Bronze layer ingests immutable event payloads wrapped in an envelope containing operational audit metadata.

### 1.1 `bronze_raw_weather_payload`
- **Format**: Parquet / JSON Lines
- **Partitioning**: `source_name` / `ingestion_date` (`YYYY-MM-DD`)

| Field Name | Data Type | Nullable | Description | Example |
|---|---|---|---|---|
| `payload_id` | UUID / String | No | Unique identifier for the ingested message | `"a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d"` |
| `source_name` | String | No | Originating service name | `"open_meteo"` |
| `endpoint_url` | String | No | Target API URL polled | `"https://api.open-meteo.com/v1/forecast"` |
| `ingested_at_utc` | Timestamp (UTC) | No | System timestamp when record hit ingestion engine | `2026-11-30T00:15:00Z` |
| `station_id` | String | No | Synthetic or sensor station identifier | `"STATION-OPENMETEO-LONDON"` |
| `latitude` | Float64 | No | Geographic latitude of observation point | `51.5074` |
| `longitude` | Float64 | No | Geographic longitude of observation point | `-0.1278` |
| `raw_payload` | JSON / String | No | Raw unparsed JSON payload returned by API | `{"current": {"temperature_2m": 12.4, ...}}` |

### 1.2 `bronze_raw_air_quality_payload`
- **Format**: Parquet / JSON Lines
- **Partitioning**: `source_name` / `ingestion_date` (`YYYY-MM-DD`)

| Field Name | Data Type | Nullable | Description | Example |
|---|---|---|---|---|
| `payload_id` | UUID / String | No | Unique identifier for the ingested message | `"b2c3d4e5-f6a7-8b9c-0d1e-2f3a4b5c6d7e"` |
| `source_name` | String | No | Originating service name | `"openaq_v3"` |
| `location_id` | Int64 | No | OpenAQ internal location/station ID | `10542` |
| `sensor_id` | Int64 | Yes | OpenAQ sensor identifier | `34921` |
| `parameter_name` | String | No | Pollutant abbreviation | `"pm25"`, `"no2"`, `"o3"` |
| `ingested_at_utc` | Timestamp (UTC) | No | System arrival timestamp | `2026-11-30T00:15:05Z` |
| `raw_payload` | JSON / String | No | Raw JSON response body | `{"value": 14.8, "unit": "µg/m³", ...}` |

---

## 2. Silver Layer (Cleansed, Typed & Harmonized Schemas)

The Silver layer unpacks nested payloads, enforces standard UTC timestamps, normalizes units, deduplicates records, and verifies data boundaries.

### 2.1 `silver_weather_observations`
- **Primary Key**: `(station_id, observation_timestamp_utc)`
- **Partitioning**: `date(observation_timestamp_utc)`

| Field Name | Data Type | Nullable | Unit | Description |
|---|---|---|---|---|
| `observation_id` | String | No | — | Deterministic hash `sha256(station_id + timestamp)` |
| `station_id` | String | No | — | Meteorological station or virtual coordinate ID |
| `observation_timestamp_utc` | Timestamp (UTC) | No | ISO 8601 | Exact timestamp of meteorological observation |
| `latitude` | Float64 | No | Degrees | Latitude rounded to 4 decimals |
| `longitude` | Float64 | No | Degrees | Longitude rounded to 4 decimals |
| `temperature_celsius` | Float32 | No | $^\circ C$ | Ambient air temperature at 2m height |
| `relative_humidity_pct` | Float32 | No | $\%$ | Relative humidity ($0.0 - 100.0$) |
| `dew_point_celsius` | Float32 | Yes | $^\circ C$ | Dew point temperature |
| `surface_pressure_hpa` | Float32 | Yes | $hPa$ | Atmospheric pressure at station elevation |
| `precipitation_mm` | Float32 | No | $mm$ | Precipitation accumulation in period |
| `wind_speed_mps` | Float32 | No | $m/s$ | Wind speed at 10m height |
| `wind_direction_deg` | Float32 | Yes | Degrees | Wind direction ($0.0 - 360.0$) |
| `solar_radiation_wm2` | Float32 | Yes | $W/m^2$ | Direct normal solar irradiance |
| `is_backfill` | Boolean | No | — | Indicator if observation came from historical backfill |
| `created_at_utc` | Timestamp (UTC) | No | ISO 8601 | Timestamp when row was transformed to Silver |

### 2.2 `silver_air_quality_measurements`
- **Primary Key**: `(station_id, parameter_name, measurement_timestamp_utc)`
- **Partitioning**: `date(measurement_timestamp_utc)`

| Field Name | Data Type | Nullable | Unit | Description |
|---|---|---|---|---|
| `measurement_id` | String | No | — | Deterministic hash `sha256(station_id + parameter + timestamp)` |
| `station_id` | String | No | — | Standardized air quality monitoring station ID |
| `parameter_name` | String | No | — | Standardized parameter code (`pm25`, `pm10`, `o3`, `no2`, `so2`, `co`) |
| `measurement_timestamp_utc` | Timestamp (UTC) | No | ISO 8601 | Measurement collection timestamp in UTC |
| `measured_value` | Float64 | No | Standard | Normalized numeric measurement value |
| `standard_unit` | String | No | — | Standardized unit ($\mu g/m^3$, $mg/m^3$) |
| `latitude` | Float64 | No | Degrees | Sensor geographic latitude |
| `longitude` | Float64 | No | Degrees | Sensor geographic longitude |
| `data_quality_flag` | String | No | — | Flag: `VALID`, `SUSPICIOUS_OUTLIER`, `INTERPOLATED` |
| `created_at_utc` | Timestamp (UTC) | No | ISO 8601 | Timestamp when record entered Silver |

### 2.3 `silver_monitoring_stations`
- **Primary Key**: `station_id`

| Field Name | Data Type | Nullable | Description |
|---|---|---|---|
| `station_id` | String | No | Unique identifier across all networks |
| `network_name` | String | No | Source network (`OPENAQ`, `OPEN_METEO`) |
| `station_name` | String | Yes | Human-readable station name |
| `country_code` | String (2) | Yes | ISO 3166-1 alpha-2 country code |
| `city_name` | String | Yes | City or municipal region |
| `latitude` | Float64 | No | Geographic latitude |
| `longitude` | Float64 | No | Geographic longitude |
| `elevation_meters` | Float32 | Yes | Elevation above sea level |
| `is_active` | Boolean | No | Operational status of the station |
| `last_seen_utc` | Timestamp (UTC) | No | Last timestamp a measurement was recorded |

---

## 3. Gold Layer (Curated Analytical Marts & Indexes)

The Gold layer exposes business-ready aggregates, correlations, and indices.

### 3.1 `gold_hourly_weather_air_quality_mart`
- **Primary Key**: `(station_id, observation_hour_utc)`
- **Partitioning**: `date(observation_hour_utc)`

| Field Name | Data Type | Description |
|---|---|---|
| `station_id` | String | Monitoring station identifier |
| `observation_hour_utc` | Timestamp (UTC) | Truncated observation hour (`YYYY-MM-DD HH:00:00Z`) |
| `avg_temperature_c` | Float32 | 1-hour average ambient temperature ($^\circ C$) |
| `avg_wind_speed_mps` | Float32 | 1-hour average wind speed ($m/s$) |
| `prevailing_wind_dir` | Float32 | Vector-averaged wind direction |
| `avg_pm25` | Float64 | 1-hour average $PM_{2.5}$ concentration ($\mu g/m^3$) |
| `avg_pm10` | Float64 | 1-hour average $PM_{10}$ concentration ($\mu g/m^3$) |
| `avg_no2` | Float64 | 1-hour average $NO_2$ concentration ($\mu g/m^3$) |
| `avg_o3` | Float64 | 1-hour average $O_3$ concentration ($\mu g/m^3$) |
| `aqi_category` | String | EPA AQI Category (`Good`, `Moderate`, `Unhealthy`, etc.) |
| `dominant_pollutant` | String | Pollutant responsible for highest sub-index |

### 3.2 `gold_daily_summary_stats`
- **Primary Key**: `(station_id, observation_date)`

| Field Name | Data Type | Description |
|---|---|---|
| `station_id` | String | Station identifier |
| `observation_date` | Date | Date of observation |
| `min_temp_c` | Float32 | Daily minimum temperature |
| `max_temp_c` | Float32 | Daily maximum temperature |
| `total_precip_mm` | Float32 | Daily accumulated precipitation |
| `max_pm25_1h` | Float64 | Peak 1-hour $PM_{2.5}$ concentration |
| `avg_pm25_24h` | Float64 | 24-hour mean $PM_{2.5}$ concentration |
| `exceedance_count` | Int32 | Number of hours exceeding WHO air quality guidelines |
