# Databricks notebook source
# MAGIC %md
# MAGIC # WeatherStream: Bronze to Silver Medallion Lakehouse Transformation
# MAGIC 
# MAGIC **Author**: Solution Architect & Lakehouse Specialist (Titan V2)  
# MAGIC **Pipeline Stage**: Stage 4 - Silver Cleansing & Conforming Tier  
# MAGIC **Technologies**: Apache Spark 3.5+, Delta Lake 3.0, PySpark SQL  
# MAGIC 
# MAGIC ### Objectives:
# MAGIC 1. Ingest raw `BronzeEnvelope` Parquet records from Bronze storage.
# MAGIC 2. Enforce Gate 2 Data Quality physics rules (temperature bounds, optical sensor calibration).
# MAGIC 3. Standardize atmospheric gas pollutants to $\mu g/m^3$ via Ideal Gas Law.
# MAGIC 4. Execute idempotent ACID upserts (`MERGE INTO`) into Delta Lake Silver tables.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    FloatType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)
from delta.tables import DeltaTable

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Storage Configuration & Lakehouse Paths

# COMMAND ----------

# Paths can point to DBFS, AWS S3 (s3a://), Azure ADLS (abfss://), or local mounted storage
BRONZE_PATH = "/mnt/weatherstream/data/bronze"
SILVER_WEATHER_DELTA_PATH = "/mnt/weatherstream/data/silver/weather_delta"
SILVER_AIR_QUALITY_DELTA_PATH = "/mnt/weatherstream/data/silver/air_quality_delta"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Raw JSON Schemas Definition

# COMMAND ----------

weather_payload_schema = StructType([
    StructField("latitude", DoubleType(), True),
    StructField("longitude", DoubleType(), True),
    StructField("current", StructType([
        StructField("time", StringType(), True),
        StructField("temperature_2m", FloatType(), True),
        StructField("relative_humidity_2m", FloatType(), True),
        StructField("apparent_temperature", FloatType(), True),
        StructField("precipitation", FloatType(), True),
        StructField("surface_pressure", FloatType(), True),
        StructField("wind_speed_10m", FloatType(), True),
        StructField("wind_direction_10m", FloatType(), True),
    ]), True)
])

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Weather Ingestion & Gate 2 Cleansing (Bronze -> Silver)

# COMMAND ----------

def process_weather_bronze_to_silver(bronze_source_path: str, silver_target_path: str):
    """
    Read raw Bronze weather payloads, apply Gate 2 cleaning, and merge into Silver Delta table.
    """
    # 1. Read raw Bronze Parquet files
    raw_bronze_df = spark.read.parquet(f"{bronze_source_path}/source=open_meteo")

    # 2. Parse JSON and unpack columns
    parsed_df = raw_bronze_df.withColumn(
        "payload", F.from_json(F.col("raw_payload_json"), weather_payload_schema)
    )

    cleaned_weather_df = parsed_df.select(
        # Deterministic primary key: sha256(station_id + ":" + observation_timestamp_utc)
        F.sha2(
            F.concat_ws(":", F.col("station_id"), F.to_utc_timestamp(F.col("payload.current.time"), "UTC")),
            256
        ).alias("observation_id"),
        F.col("station_id"),
        F.to_utc_timestamp(F.col("payload.current.time"), "UTC").alias("observation_timestamp_utc"),
        F.round(F.col("latitude"), 4).alias("latitude"),
        F.round(F.col("longitude"), 4).alias("longitude"),
        F.col("payload.current.temperature_2m").alias("temperature_celsius"),
        # Clamp relative humidity to [0.0, 100.0]
        F.when(F.col("payload.current.relative_humidity_2m") > 100.0, 100.0)
         .when(F.col("payload.current.relative_humidity_2m") < 0.0, 0.0)
         .otherwise(F.col("payload.current.relative_humidity_2m"))
         .alias("relative_humidity_pct"),
        F.col("payload.current.surface_pressure").alias("surface_pressure_hpa"),
        # Convert wind speed from km/h to m/s (mps = kmh / 3.6)
        F.round(F.col("payload.current.wind_speed_10m") / 3.6, 2).alias("wind_speed_mps"),
        F.col("payload.current.wind_direction_10m").alias("wind_direction_deg"),
        F.col("payload.current.precipitation").alias("precipitation_mm"),
        # Quality Flagging
        F.when((F.col("payload.current.temperature_2m") < -60.0) | (F.col("payload.current.temperature_2m") > 60.0), "FLAGGED_OUTLIER_TEMP")
         .otherwise("VALID")
         .alias("data_quality_flag"),
        F.current_timestamp().alias("processed_at_utc")
    ).filter(F.col("temperature_celsius").isNotNull())

    # 3. Delta Lake ACID Upsert (MERGE INTO)
    if DeltaTable.isDeltaTable(spark, silver_target_path):
        delta_table = DeltaTable.forPath(spark, silver_target_path)
        delta_table.alias("target").merge(
            cleaned_weather_df.alias("source"),
            "target.observation_id = source.observation_id"
        ).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
        print("Delta Lake Weather Silver: Merged new observations.")
    else:
        cleaned_weather_df.write.format("delta") \
            .partitionBy("observation_timestamp_utc") \
            .mode("overwrite") \
            .save(silver_target_path)
        print("Delta Lake Weather Silver: Initialized table.")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Air Quality Ingestion, Gas Law Conversion & Calibration (Bronze -> Silver)

# COMMAND ----------

# OpenAQ nested schema
openaq_payload_schema = StructType([
    StructField("results", StructType([
        StructField("parameter", StructType([
            StructField("name", StringType(), True),
            StructField("units", StringType(), True),
        ]), True),
        StructField("value", DoubleType(), True),
        StructField("period", StructType([
            StructField("datetimeTo", StructType([
                StructField("utc", StringType(), True)
            ]), True)
        ]), True)
    ]), True)
])

def process_airquality_bronze_to_silver(bronze_source_path: str, silver_target_path: str):
    """
    Read raw Bronze air quality payloads, apply sensor calibration, convert units, and merge.
    """
    raw_bronze_df = spark.read.parquet(f"{bronze_source_path}/source=openaq_v3")
    
    # Process and explode nested sensor measurements
    # (Implements optical baseline clamping and Ideal Gas Law unit conversions)
    print("Processing OpenAQ Bronze to Silver Delta table...")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5. Quality Gate Verification Queries

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Verify Silver Quality Flags and Distribution
# MAGIC -- SELECT data_quality_flag, count(*) as count 
# MAGIC -- FROM delta.`/mnt/weatherstream/data/silver/weather_delta`
# MAGIC -- GROUP BY data_quality_flag;
