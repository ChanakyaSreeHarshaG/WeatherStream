# Databricks Community Edition Setup & Lakehouse Operations Guide

> **Zero-Cost Enterprise Lakehouse Architecture ($0.00)**  
> This guide outlines how to execute the WeatherStream Medallion Lakehouse on **Databricks Community Edition** without incurring any cloud infrastructure costs or requiring a credit card.

---

## 1. Overview of Databricks Community Edition
Databricks Community Edition provides a free cloud-hosted Apache Spark and Delta Lake environment tailored for developers, researchers, and data engineers:
- **Compute**: Single-node micro-cluster with a **15.3 GB RAM** driver node and 2 Spark cores.
- **Engine**: Apache Spark 3.5.x, Delta Lake 3.x, and MLflow pre-installed.
- **Cost**: **$0.00 forever** (no credit card required; inactive clusters auto-terminate after 2 hours of idle time).
- **Storage**: Databricks File System (DBFS) and Databricks Volumes.

---

## 2. Step-by-Step Account Provisioning

1. Navigate to the official signup page:  
   👉 [https://community.cloud.databricks.com/](https://community.cloud.databricks.com/)
2. Fill in your Name, Email, Company ("Self / Developer"), and Title ("Data Engineer").
3. When prompted to choose a cloud provider, look for the subtle link:  
   **"Get started with Community Edition"** (Do **NOT** select AWS, Azure, or GCP 14-day trials, as those require cloud billing accounts).
4. Verify your email address via the automated confirmation link and set your password.
5. Log in to your personal Databricks workspace: `https://community.cloud.databricks.com/?o=...`.

---

## 3. Creating the Single-Node Spark Cluster

1. In the left navigation sidebar, click on **Compute**.
2. Click the blue **Create compute** button in the upper right.
3. Configure your cluster with the following parameters:
   - **Cluster Name**: `weatherstream-driver`
   - **Cluster Mode**: Single Node (enforced by Community Edition)
   - **Databricks Runtime Version**: `Runtime 14.3 LTS (Scala 2.12, Spark 3.5.0)` or higher.
   - **Node Type**: Standard (15.3 GB Memory, 2 Cores)
4. Click **Create Cluster**. Provisioning takes approximately 2-3 minutes.

---

## 4. Importing the WeatherStream Notebook Suite

The WeatherStream repository includes three production-grade PySpark & Delta Lake notebooks located under `notebooks/databricks/`:

| Notebook | Purpose | Technologies |
|---|---|---|
| `01_bronze_to_silver_lakehouse.py` | Unpacks raw Bronze Parquet, applies Gate 2 physics validation, and executes Delta `MERGE INTO` (upsert). | PySpark, Delta Lake ACID, Auto Loader |
| `02_silver_to_gold_marts.py` | Spatially cross-joins air quality sensors to weather models via Haversine distance, computes US EPA AQI, and builds Gold analytical marts. | PySpark SQL, Window Functions, Haversine UDF |
| `03_gold_to_postgresql_serving.py` | Pushes curated Gold marts to PostgreSQL via Spark JDBC and runs `OPTIMIZE` with `ZORDER BY (station_id, observation_hour_utc)`. | Spark JDBC, Delta OPTIMIZE, Z-ORDER |

### How to Import:
1. In your Databricks workspace, click **Workspace** -> **Users** -> your username.
2. Right-click in your user directory and select **Import**.
3. Choose **Import from File** or **URL**:
   - To import directly from GitHub, select **URL** and enter the raw GitHub link:
     `https://raw.githubusercontent.com/ChanakyaSreeHarshaG/WeatherStream/main/notebooks/databricks/01_bronze_to_silver_lakehouse.py`
   - Alternatively, drag-and-drop the local `.py` files from your local workspace `notebooks/databricks/`.
4. Databricks automatically converts the files into interactive notebooks.

---

## 5. Simulating DBFS Directory Mounts

To allow the notebooks to access Bronze Parquet files landed locally:
1. In a new scratch notebook, create the lakehouse directory structure on DBFS:
   ```python
   dbutils.fs.mkdirs("/mnt/lakehouse/bronze/weather")
   dbutils.fs.mkdirs("/mnt/lakehouse/bronze/airquality")
   dbutils.fs.mkdirs("/mnt/lakehouse/silver/weather_observations")
   dbutils.fs.mkdirs("/mnt/lakehouse/silver/air_quality_measurements")
   dbutils.fs.mkdirs("/mnt/lakehouse/gold/gold_station_hourly_mart")
   ```
2. Upload test Bronze Parquet files via **Data** -> **Upload data to DBFS** or run the synthetic generators included in the notebooks.

---

## 6. Running the Pipeline & Verifying Delta Transactions

### Step 1: Execute `01_bronze_to_silver_lakehouse`
- Attach the notebook to your running `weatherstream-driver` cluster.
- Click **Run all**.
- Verify that Delta Lake creates the tables and handles duplicates using `MERGE INTO`:
  ```sql
  %sql
  SELECT count(*) FROM delta.`/mnt/lakehouse/silver/weather_observations`;
  ```

### Step 2: Execute `02_silver_to_gold_marts`
- Run all cells.
- Verify Haversine nearest-neighbor spatial matching and piecewise EPA AQI calculations:
  ```sql
  %sql
  SELECT station_id, observation_hour_utc, avg_pm25, avg_wind_speed_mps, aqi_value, aqi_category, dominant_pollutant 
  FROM delta.`/mnt/lakehouse/gold/gold_station_hourly_mart`
  ORDER BY aqi_value DESC LIMIT 5;
  ```

### Step 3: Execute `03_gold_to_postgresql_serving`
- Run Delta `OPTIMIZE` with `ZORDER BY`:
  ```sql
  %sql
  OPTIMIZE delta.`/mnt/lakehouse/gold/gold_station_hourly_mart`
  ZORDER BY (station_id, observation_hour_utc);
  ```
- Inspect the Delta Lake commit log:
  ```sql
  %sql
  DESCRIBE HISTORY delta.`/mnt/lakehouse/gold/gold_station_hourly_mart`;
  ```
  You will see explicit ACID transaction entries:
  - Version 0: `WRITE` (initial mart creation)
  - Version 1: `MERGE` (upsert ingestion)
  - Version 2: `OPTIMIZE` (compaction & Z-Order clustering)

---

## 7. Cost & Compliance Verification
- **Cloud Infrastructure Cost**: **$0.00**
- **Cluster Termination**: Idle clusters automatically shut down after 120 minutes.
- **Enterprise Skills Demonstrated**: Delta Lake Medallion Architecture, PySpark DataFrames, Spatial UDFs, Regulatory AQI algorithms, Delta Auto Loader, ACID `MERGE INTO`, and `Z-ORDER` data skipping indexing.
