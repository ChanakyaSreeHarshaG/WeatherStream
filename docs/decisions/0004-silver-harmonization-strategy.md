# ADR 0004: Silver Layer Data Cleansing, Unit Standardization & Dual-Execution Architecture

- **Status**: Accepted
- **Date**: 2026-11-30
- **Author**: Solution Architect & Lakehouse Specialist (Titan V2)
- **Decider**: User / Project Owner

---

## 1. Context & Problem Statement
Raw Bronze event data arrives with disparate time formatting, non-standardized units (e.g. wind in $km/h$, toxic gases in $ppm$ or $ppb$ instead of $\mu g/m^3$), physical sensor anomalies (optical particulate sensors reading negative drift down to $-5.0\,\mu g/m^3$), and redundant duplicates across repeated polls. If analytical queries or machine learning models consume raw Bronze directly, calculations become distorted and scientifically invalid.

Furthermore, we need an architecture that gives **both** immediate local testing capabilities ($0.00 zero-cost offline laptop mode) and **enterprise Databricks / Apache Spark Lakehouse exposure**.

---

## 2. Decision
We establish a **Gate 2 Silver Layer Cleansing & Harmonization Engine** with a **dual-execution architecture**:
1. **Local Transformation Engine** (`src/transformers/silver_cleaner.py`): Python, Polars & PyArrow engine for fast, zero-cloud-bill local execution.
2. **Databricks PySpark Notebook** (`notebooks/databricks/01_bronze_to_silver_lakehouse.py`): Distributed Apache Spark & Delta Lake `MERGE INTO` pipeline for enterprise cloud execution.
3. **Physical & Gas Law Rules**:
   - Ideal Gas Law conversion: $\text{Concentration}(\mu g/m^3) = \frac{\text{Concentration}(ppb) \times \text{Molecular Weight}}{24.45}$.
   - Optical sensor calibration: values between $-5.0$ and $0.0\,\mu g/m^3$ clamped to $0.0$ (`NEGATIVE_BASELINE_CLAMPED`), values $< -5.0$ rejected.
   - Wind speed standardized from $km/h$ to $m/s$ ($v_{m/s} = v_{km/h} / 3.6$).
   - Deterministic SHA-256 primary key generation for idempotent deduplication.

---

## 3. Evaluation Against Required Architecture Questions

### Question 1: What decision was made?
We designed and implemented the Silver Layer normalization engine, enforcing physical bounds, unit conversions via molecular gas formulas, and deduplication across both local Parquet and Databricks Delta Lake formats.

### Question 2: Why was it necessary?
Raw environmental data from disparate global networks cannot be aggregated without unit parity and physical plausibility filtering. Standardizing to UTC and uniform metric units is mandatory before spatial correlation in Gold.

### Question 3: What alternatives were considered?
1. *In-Database SQL Views*: Transform inside PostgreSQL via SQL views. Discarded because transformations on millions of raw JSON records overwhelm transactional databases.
2. *Local-Only Python*: Transform only with Pandas/Polars. Discarded because it fails to provide distributed Spark and Delta Lake exposure.
3. *Cloud-Only Databricks*: Force every transformation to run on cloud Spark. Discarded because it violates the offline local development and zero-cost guarantee when cloud connectivity is unavailable.

### Question 4: Why was this approach selected?
The dual-engine approach provides complete local independence (100% testable on a laptop in seconds) while producing production-grade PySpark code directly deployable to Databricks workspaces.

### Question 5: What are its advantages and disadvantages?
- **Advantages**:
  - Offline reproducibility and sub-second unit test execution.
  - Zero cloud dependencies or costs for daily development.
  - Full enterprise exposure to Delta Lake ACID `MERGE INTO` and PySpark DataFrames.
- **Disadvantages**:
  - Two parallel implementations of the transformation logic must remain functionally synchronized.

### Question 6: What files, modules, schemas, or workflows are affected?
- `src/transformers/silver_cleaner.py`
- `notebooks/databricks/01_bronze_to_silver_lakehouse.py`
- `docs/data-dictionary.md` (Silver layer schema definitions)
- `tests/unit/test_silver_cleaner.py`

### Question 7: How does the implementation reflect this decision?
- `SilverDataCleaner` extracts raw JSON from Bronze Parquet, converts units, evaluates physics bounds, generates `observation_id` / `measurement_id`, and writes Snappy-compressed Parquet partitioned by `date=YYYY-MM-DD`.
- The Databricks notebook mirrors these exact transformations using PySpark expressions and Delta Lake tables.

### Question 8: What future limitations or consequences should we understand?
- If new sensor pollutants (e.g. Volatile Organic Compounds / VOCs) are introduced, their molecular weights must be registered in `GAS_MOLECULAR_WEIGHTS`.
