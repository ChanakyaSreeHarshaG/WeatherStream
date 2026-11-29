"""End-to-End Streaming Pipeline Runner (Ingestion -> Kafka -> Bronze Parquet)."""

import asyncio
import logging
from typing import Optional

from src.ingestion.clients.open_meteo_client import OpenMeteoClient
from src.ingestion.clients.openaq_client import OpenAQClient
from src.ingestion.landing_writer import BronzeLandingWriter
from src.streaming.config import KafkaConfig
from src.streaming.consumer import WeatherStreamKafkaConsumer
from src.streaming.producer import WeatherStreamKafkaProducer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("weatherstream.pipeline_runner")


async def run_pipeline_cycle(
    latitude: float = 52.52,
    longitude: float = 13.419,
    weather_station_id: str = "STATION-BERLIN-01",
    openaq_location_id: int = 3,
    kafka_config: Optional[KafkaConfig] = None,
):
    """
    Execute a single end-to-end streaming cycle:
    1. Fetch live weather & air quality telemetry.
    2. Stream events to Kafka topics.
    3. Consume streamed events and land to Bronze Parquet.
    """
    config = kafka_config or KafkaConfig()
    landing_writer = BronzeLandingWriter()

    logger.info("=== STEP 1: Ingesting Live Telemetry ===")
    async with OpenMeteoClient() as meteo_client, OpenAQClient() as aq_client:
        weather_envelope = await meteo_client.fetch_current_and_forecast(
            latitude=latitude,
            longitude=longitude,
            station_id=weather_station_id,
        )
        logger.info(f"Fetched weather for {weather_station_id}: {weather_envelope.raw_payload['current']['temperature_2m']}°C")

        aq_envelope = await aq_client.fetch_latest_measurements(
            location_id=openaq_location_id,
            latitude=latitude,
            longitude=longitude,
        )
        logger.info(f"Fetched air quality for location {openaq_location_id}: {len(aq_envelope.raw_payload['results'])} measurements")

    logger.info("=== STEP 2: Publishing Envelopes to Apache Kafka ===")
    async with WeatherStreamKafkaProducer(config=config) as producer:
        meta_weather = await producer.publish_envelope(weather_envelope)
        logger.info(f"Published weather to {config.topic_weather} [Partition: {meta_weather.partition}, Offset: {meta_weather.offset}]")

        meta_aq = await producer.publish_envelope(aq_envelope)
        logger.info(f"Published air quality to {config.topic_air_quality} [Partition: {meta_aq.partition}, Offset: {meta_aq.offset}]")

    logger.info("=== STEP 3: Consuming Events and Landing to Bronze Parquet ===")
    async with WeatherStreamKafkaConsumer(config=config, landing_writer=landing_writer) as consumer:
        landed_count, file_paths = await consumer.consume_and_land_batch(max_records=10, timeout_ms=3000)
        logger.info(f"Successfully consumed and landed {landed_count} events to:")
        for path in file_paths:
            logger.info(f" - {path}")

    logger.info("=== PIPELINE CYCLE COMPLETE ===")


if __name__ == "__main__":
    asyncio.run(run_pipeline_cycle())
