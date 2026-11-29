-- WeatherStream PostgreSQL Relational Serving Schema

-- 1. Monitoring Stations Registry
CREATE TABLE IF NOT EXISTS monitoring_stations (
    station_id VARCHAR(64) PRIMARY KEY,
    network_name VARCHAR(32) NOT NULL,
    station_name VARCHAR(255),
    country_code VARCHAR(10),
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_seen_utc TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at_utc TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_stations_coords ON monitoring_stations(latitude, longitude);

-- 2. Ingestion Watermarks (Prevents duplicate polling)
CREATE TABLE IF NOT EXISTS pipeline_watermarks (
    station_id VARCHAR(64) NOT NULL,
    source_name VARCHAR(32) NOT NULL,
    last_ingested_timestamp_utc TIMESTAMPTZ NOT NULL,
    updated_at_utc TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (station_id, source_name)
);

-- 3. Gold Analytical Mart (Serving Layer)
CREATE TABLE IF NOT EXISTS gold_station_hourly_mart (
    station_id VARCHAR(64) NOT NULL,
    observation_hour_utc TIMESTAMPTZ NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    matched_weather_station_id VARCHAR(64),
    distance_to_weather_km DOUBLE PRECISION,
    avg_temperature_c DOUBLE PRECISION,
    avg_wind_speed_mps DOUBLE PRECISION,
    avg_relative_humidity_pct DOUBLE PRECISION,
    surface_pressure_hpa DOUBLE PRECISION,
    total_precipitation_mm DOUBLE PRECISION,
    avg_pm25 DOUBLE PRECISION,
    avg_pm10 DOUBLE PRECISION,
    avg_o3 DOUBLE PRECISION,
    avg_no2 DOUBLE PRECISION,
    avg_so2 DOUBLE PRECISION,
    avg_co DOUBLE PRECISION,
    aqi_value INTEGER,
    aqi_category VARCHAR(64),
    dominant_pollutant VARCHAR(32),
    health_advisory TEXT,
    created_at_utc TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (station_id, observation_hour_utc)
);

CREATE INDEX IF NOT EXISTS idx_gold_hour ON gold_station_hourly_mart(observation_hour_utc DESC);
CREATE INDEX IF NOT EXISTS idx_gold_aqi ON gold_station_hourly_mart(aqi_value DESC);
CREATE INDEX IF NOT EXISTS idx_gold_category ON gold_station_hourly_mart(aqi_category);

-- 4. Dead Letter Quarantine Log
CREATE TABLE IF NOT EXISTS pipeline_dead_letter_records (
    error_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_name VARCHAR(64) NOT NULL,
    station_id VARCHAR(64),
    error_type VARCHAR(64) NOT NULL,
    error_message TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    created_at_utc TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_dlq_created ON pipeline_dead_letter_records(created_at_utc DESC);
