"""End-to-End Streaming & Lakehouse Pipeline Runner.

Ingestion (Open-Meteo + OpenAQ)
  -> Kafka Streaming (Topics)
  -> Bronze Parquet Landing
  -> Silver Cleansing & Calibration
  -> Gold Spatio-Temporal Join & EPA AQI Mart
  -> PostgreSQL Serving Tier Sync
"""

import asyncio
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import polars as pl

from src.database.connection import DatabaseConnectionManager
from src.database.migrations import apply_migrations
from src.database.queries import DatabaseQueryService
from src.database.sync_service import DatabaseSyncService
from src.ingestion.clients.open_meteo_client import OpenMeteoClient
from src.ingestion.clients.openaq_client import OpenAQClient
from src.ingestion.landing_writer import BronzeLandingWriter
from src.streaming.config import KafkaConfig
from src.streaming.consumer import WeatherStreamKafkaConsumer
from src.streaming.producer import WeatherStreamKafkaProducer
from src.transformers.gold_aggregator import GoldAggregator
from src.transformers.silver_cleaner import SilverDataCleaner

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("weatherstream.pipeline_runner")


async def run_full_lakehouse_pipeline(
    latitude: float = 48.137,
    longitude: float = 11.565,
    weather_station_id: str = "STATION-MUNICH-01",
    openaq_location_id: int = 2669,
    kafka_config: Optional[KafkaConfig] = None,
) -> Dict[str, Any]:
    """
    Execute a full end-to-end pipeline run across all 6 tiers:
    1. Ingest live weather and air quality telemetry.
    2. Stream to Apache Kafka topics.
    3. Consume and land to Bronze Parquet.
    4. Transform Bronze to Silver Parquet (cleansing & calibration).
    5. Aggregate Silver to Gold Mart (spatial join & EPA AQI).
    6. Synchronize Gold Mart into PostgreSQL serving tier.
    7. Query and return operational serving metrics.
    """
    config = kafka_config or KafkaConfig()
    landing_writer = BronzeLandingWriter()
    silver_cleaner = SilverDataCleaner()
    gold_aggregator = GoldAggregator()
    db_manager = DatabaseConnectionManager()

    logger.info("================================================================")
    logger.info("STAGE 1: Ingesting Live Telemetry (Open-Meteo & OpenAQ)")
    logger.info("================================================================")
    async with OpenMeteoClient() as meteo_client, OpenAQClient() as aq_client:
        weather_envelope = await meteo_client.fetch_current_and_forecast(
            latitude=latitude,
            longitude=longitude,
            station_id=weather_station_id,
        )
        temp_c = weather_envelope.raw_payload.get("current", {}).get("temperature_2m", "N/A")
        logger.info(f"Fetched weather for {weather_station_id}: {temp_c}°C")

        aq_envelope = await aq_client.fetch_latest_measurements(
            location_id=openaq_location_id,
            latitude=latitude,
            longitude=longitude,
        )
        meas_count = len(aq_envelope.raw_payload.get("results", []))
        logger.info(f"Fetched air quality for location {openaq_location_id}: {meas_count} measurements")

    logger.info("================================================================")
    logger.info("STAGE 2: Streaming Events into Apache Kafka Topics")
    logger.info("================================================================")
    async with WeatherStreamKafkaProducer(config=config) as producer:
        meta_weather = await producer.publish_envelope(weather_envelope)
        logger.info(f"Published weather to {config.topic_weather} [Part: {meta_weather.partition}, Offset: {meta_weather.offset}]")

        meta_aq = await producer.publish_envelope(aq_envelope)
        logger.info(f"Published air quality to {config.topic_air_quality} [Part: {meta_aq.partition}, Offset: {meta_aq.offset}]")

    logger.info("================================================================")
    logger.info("STAGE 3: Consuming Kafka Stream & Landing Bronze Parquet")
    logger.info("================================================================")
    async with WeatherStreamKafkaConsumer(config=config, landing_writer=landing_writer) as consumer:
        landed_count, bronze_files = await consumer.consume_and_land_batch(max_records=10, timeout_ms=3000)
        logger.info(f"Landed {landed_count} records across {len(bronze_files)} Bronze Parquet files.")

    logger.info("================================================================")
    logger.info("STAGE 4: Silver Layer Harmonization, Calibration & Quality Gates")
    logger.info("================================================================")
    # Parse landed envelopes through Silver Data Cleaner
    weather_dict = weather_envelope.model_dump(mode="json")
    aq_dict = aq_envelope.model_dump(mode="json")

    silver_weather = silver_cleaner.clean_weather_record(weather_dict)
    silver_aq = silver_cleaner.clean_air_quality_record(aq_dict)

    silver_weather_files = silver_cleaner.save_silver_records("weather", silver_weather)
    silver_aq_files = silver_cleaner.save_silver_records("airquality", silver_aq)
    logger.info(f"Saved {len(silver_weather)} Silver weather records and {len(silver_aq)} Silver AQ measurements.")

    logger.info("================================================================")
    logger.info("STAGE 5: Gold Spatio-Temporal Join & Regulatory EPA AQI Mart")
    logger.info("================================================================")
    gold_rows = gold_aggregator.build_hourly_mart(
        weather_records=silver_weather,
        air_quality_records=silver_aq,
        max_distance_km=50.0,
    )
    gold_files = gold_aggregator.save_gold_hourly_mart(gold_rows)
    logger.info(f"Generated {len(gold_rows)} Gold hourly mart records across {len(gold_files)} Parquet partitions.")

    logger.info("================================================================")
    logger.info("STAGE 6: Synchronizing Gold Mart into PostgreSQL Serving Tier")
    logger.info("================================================================")
    await apply_migrations(db_manager)
    sync_service = DatabaseSyncService(db_manager)

    # Register monitoring stations in PostgreSQL
    aq_st_id = aq_envelope.station_id
    await sync_service.upsert_station(
        station_id=aq_st_id,
        network_name="openaq",
        station_name=f"OpenAQ Location {openaq_location_id}",
        country_code="DE",
        latitude=latitude,
        longitude=longitude,
        is_active=True,
    )
    await sync_service.upsert_station(
        station_id=weather_station_id,
        network_name="open_meteo",
        station_name=f"Open-Meteo Grid {latitude},{longitude}",
        country_code="DE",
        latitude=latitude,
        longitude=longitude,
        is_active=True,
    )

    # Upsert Gold Mart batch
    synced_count = await sync_service.upsert_gold_mart_batch(gold_rows)
    logger.info(f"Synchronized {synced_count} records into gold_station_hourly_mart table.")

    # Update pipeline watermarks
    now_utc = datetime.now(timezone.utc)
    await sync_service.update_watermark(aq_st_id, "openaq_lakehouse_pipeline", now_utc)
    await sync_service.update_watermark(weather_station_id, "openmeteo_lakehouse_pipeline", now_utc)

    logger.info("================================================================")
    logger.info("STAGE 7: Querying Serving Endpoints from PostgreSQL")
    logger.info("================================================================")
    query_service = DatabaseQueryService(db_manager)
    latest_metrics = await query_service.get_latest_station_metrics(aq_st_id)
    worst_stations = await query_service.get_top_worst_aqi_stations(limit=5)
    correlations = await query_service.get_wind_particulate_correlation_data(aq_st_id, limit_hours=5)

    await db_manager.close()

    summary = {
        "status": "SUCCESS",
        "bronze_records_landed": landed_count,
        "silver_weather_records": len(silver_weather),
        "silver_aq_records": len(silver_aq),
        "gold_mart_records": len(gold_rows),
        "postgres_synced_rows": synced_count,
        "latest_station_metrics": latest_metrics,
        "top_worst_aqi_stations": worst_stations,
        "wind_pm_correlations": correlations,
    }
    logger.info(f"Pipeline Run Summary: {json.dumps(summary, default=str, indent=2)}")
    return summary


if __name__ == "__main__":
    asyncio.run(run_full_lakehouse_pipeline())
