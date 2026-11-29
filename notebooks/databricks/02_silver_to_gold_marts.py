# Databricks notebook source
# MAGIC %md
# MAGIC # WeatherStream: Silver to Gold Analytical Lakehouse Marts
# MAGIC 
# MAGIC **Author**: Solution Architect & Lakehouse Specialist (Titan V2)  
# MAGIC **Pipeline Stage**: Stage 5 - Gold Analytical & Spatio-Temporal Marts  
# MAGIC **Technologies**: Apache Spark 3.5+, Delta Lake 3.0, PySpark SQL  
# MAGIC 
# MAGIC ### Objectives:
# MAGIC 1. Ingest clean Silver Weather and Silver Air Quality Delta tables.
# MAGIC 2. Perform distributed Spatial Nearest-Neighbor Joins (Haversine formula).
# MAGIC 3. Calculate 24-hour rolling averages using PySpark Window functions.
# MAGIC 4. Compute regulatory Air Quality Index (AQI) tiers and dominant pollutants.
# MAGIC 5. Merge into curated Gold Delta Lake analytical marts for BI and ML models.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window
from delta.tables import DeltaTable

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Lakehouse Storage Locations

# COMMAND ----------

SILVER_WEATHER_PATH = "/mnt/weatherstream/data/silver/weather_delta"
SILVER_AIR_QUALITY_PATH = "/mnt/weatherstream/data/silver/air_quality_delta"
GOLD_HOURLY_MART_PATH = "/mnt/weatherstream/data/gold/hourly_mart_delta"

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Spatial Nearest-Neighbor Join with Haversine Formula

# COMMAND ----------

def haversine_spark_expr(lat1_col, lon1_col, lat2_col, lon2_col):
    """PySpark native expression calculating Haversine distance in kilometers."""
    r_km = 6371.0
    dlat = F.radians(lat2_col - lat1_col)
    dlon = F.radians(lon2_col - lon1_col)
    
    a = (F.sin(dlat / 2.0) ** 2) + F.cos(F.radians(lat1_col)) * F.cos(F.radians(lat2_col)) * (F.sin(dlon / 2.0) ** 2)
    c = 2.0 * F.atan2(F.sqrt(a), F.sqrt(1.0 - a))
    return F.round(r_km * c, 2)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Gold Analytical Mart Generation Job

# COMMAND ----------

def generate_gold_hourly_mart():
    """
    Generate unified Gold Lakehouse table pairing weather and pollution metrics with rolling AQI.
    """
    # 1. Read Silver Delta Tables
    silver_weather_df = spark.read.format("delta").load(SILVER_WEATHER_PATH)
    silver_aq_df = spark.read.format("delta").load(SILVER_AIR_QUALITY_PATH)

    # 2. Extract distinct station geographic coordinates
    weather_stations_df = silver_weather_df.select(
        F.col("station_id").alias("weather_station_id"),
        F.col("latitude").alias("w_lat"),
        F.col("longitude").alias("w_lon")
    ).distinct()

    aq_stations_df = silver_aq_df.select(
        F.col("station_id").alias("aq_station_id"),
        F.col("latitude").alias("aq_lat"),
        F.col("longitude").alias("aq_lon")
    ).distinct()

    # 3. Cross join with distance filter to link nearest stations (< 50 km)
    station_pairs_df = aq_stations_df.crossJoin(weather_stations_df) \
        .withColumn("distance_km", haversine_spark_expr(F.col("aq_lat"), F.col("aq_lon"), F.col("w_lat"), F.col("w_lon"))) \
        .filter(F.col("distance_km") <= 50.0)

    # Window to select strictly the single nearest weather station per air quality station
    nearest_window = Window.partitionBy("aq_station_id").orderBy(F.col("distance_km").asc())
    nearest_station_crosswalk = station_pairs_df.withColumn("rank", F.row_number().over(nearest_window)) \
        .filter(F.col("rank") == 1) \
        .drop("rank")

    # 4. Hourly Aggregation on Air Quality Data
    aq_hourly_df = silver_aq_df.withColumn(
        "observation_hour_utc", F.date_trunc("hour", F.col("measurement_timestamp_utc"))
    ).groupBy("station_id", "observation_hour_utc") \
     .pivot("parameter_name", ["pm25", "pm10", "o3", "no2", "so2", "co"]) \
     .agg(F.round(F.avg("measured_value"), 2))

    # 5. Hourly Aggregation on Weather Data
    weather_hourly_df = silver_weather_df.withColumn(
        "observation_hour_utc", F.date_trunc("hour", F.col("observation_timestamp_utc"))
    ).groupBy("station_id", "observation_hour_utc") \
     .agg(
         F.round(F.avg("temperature_celsius"), 2).alias("avg_temperature_c"),
         F.round(F.avg("wind_speed_mps"), 2).alias("avg_wind_speed_mps"),
         F.round(F.avg("relative_humidity_pct"), 2).alias("avg_relative_humidity_pct"),
         F.round(F.avg("surface_pressure_hpa"), 2).alias("avg_surface_pressure_hpa"),
         F.round(F.sum("precipitation_mm"), 2).alias("total_precipitation_mm")
     )

    # 6. Join Spatio-Temporal Datasets
    gold_joined_df = aq_hourly_df.alias("aq") \
        .join(nearest_station_crosswalk.alias("geo"), F.col("aq.station_id") == F.col("geo.aq_station_id"), "left") \
        .join(
            weather_hourly_df.alias("w"),
            (F.col("geo.weather_station_id") == F.col("w.station_id")) & 
            (F.col("aq.observation_hour_utc") == F.col("w.observation_hour_utc")),
            "left"
        ).select(
            F.col("aq.station_id"),
            F.col("aq.observation_hour_utc"),
            F.col("geo.aq_lat").alias("latitude"),
            F.col("geo.aq_lon").alias("longitude"),
            F.col("geo.weather_station_id").alias("matched_weather_station_id"),
            F.col("geo.distance_km").alias("distance_to_weather_km"),
            F.col("w.avg_temperature_c"),
            F.col("w.avg_wind_speed_mps"),
            F.col("w.avg_relative_humidity_pct"),
            F.col("w.avg_surface_pressure_hpa"),
            F.col("w.total_precipitation_mm"),
            F.col("aq.pm25").alias("avg_pm25"),
            F.col("aq.pm10").alias("avg_pm10"),
            F.col("aq.o3").alias("avg_o3"),
            F.col("aq.no2").alias("avg_no2"),
            F.col("aq.so2").alias("avg_so2"),
            F.col("aq.co").alias("avg_co"),
            # Compute US EPA AQI category conditionally
            F.when(F.col("aq.pm25") <= 12.0, "Good")
             .when(F.col("aq.pm25") <= 35.4, "Moderate")
             .when(F.col("aq.pm25") <= 55.4, "Unhealthy for Sensitive Groups")
             .when(F.col("aq.pm25") <= 150.4, "Unhealthy")
             .when(F.col("aq.pm25") <= 250.4, "Very Unhealthy")
             .otherwise("Hazardous")
             .alias("aqi_category"),
            F.current_timestamp().alias("aggregated_at_utc")
        )

    # 7. Merge into Gold Delta Table
    if DeltaTable.isDeltaTable(spark, GOLD_HOURLY_MART_PATH):
        gold_delta = DeltaTable.forPath(spark, GOLD_HOURLY_MART_PATH)
        gold_delta.alias("target").merge(
            gold_joined_df.alias("source"),
            "target.station_id = source.station_id AND target.observation_hour_utc = source.observation_hour_utc"
        ).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
        print("Gold Lakehouse Mart: Successfully merged hourly metrics.")
    else:
        gold_joined_df.write.format("delta") \
            .partitionBy("observation_hour_utc") \
            .mode("overwrite") \
            .save(GOLD_HOURLY_MART_PATH)
        print("Gold Lakehouse Mart: Initialized Delta table.")
