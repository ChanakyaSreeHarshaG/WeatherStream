"""Silver Layer Transformation Engine: Cleansing, Unit Standardization & Physics Validation."""

import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import pyarrow as pa
import pyarrow.parquet as pq

logger = logging.getLogger("weatherstream.transformers.silver")

# Molecular weights in g/mol for standard atmospheric pollutants
GAS_MOLECULAR_WEIGHTS = {
    "o3": 48.00,
    "no2": 46.01,
    "so2": 64.07,
    "co": 28.01,
}

# Standard molar volume at 20°C (293.15 K) and 1 atm (1013.25 hPa) in L/mol
STANDARD_MOLAR_VOLUME = 24.45


class SilverDataCleaner:
    """Performs Gate 2 cleaning, unit standardization, and deduplication for Silver Layer."""

    def __init__(self, silver_base_dir: Union[str, Path] = "./data/silver"):
        self.silver_base_dir = Path(silver_base_dir)
        self.weather_dir = self.silver_base_dir / "weather_observations"
        self.airquality_dir = self.silver_base_dir / "air_quality_measurements"

    @staticmethod
    def generate_hash_id(*parts: str) -> str:
        """Create a deterministic SHA-256 identifier from component strings."""
        combined = ":".join(str(p).strip() for p in parts)
        return hashlib.sha256(combined.encode("utf-8")).hexdigest()

    @staticmethod
    def normalize_timestamp(ts_raw: Union[str, datetime]) -> str:
        """Standardize any timestamp to ISO-8601 UTC string."""
        if isinstance(ts_raw, datetime):
            dt = ts_raw
        else:
            clean_str = ts_raw.replace("Z", "+00:00")
            dt = datetime.fromisoformat(clean_str)

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()

    @classmethod
    def convert_gas_units(cls, parameter: str, value: float, current_unit: str) -> Tuple[float, str]:
        """
        Convert gas concentration from ppm or ppb to standard ug/m3 (or mg/m3 for CO).
        Formula: concentration (ug/m3) = concentration (ppb) * Molecular Weight / 24.45
        """
        param_clean = parameter.lower().strip()
        unit_clean = current_unit.lower().strip()

        # If already ug/m3 or mg/m3, return as is
        if unit_clean in ("µg/m³", "ug/m3", "mg/m3"):
            return value, current_unit

        mol_weight = GAS_MOLECULAR_WEIGHTS.get(param_clean)
        if not mol_weight:
            return value, current_unit  # Unknown gas, preserve original

        # Convert ppm to ppb first if needed
        ppb_value = value * 1000.0 if "ppm" in unit_clean else value

        # Convert ppb to ug/m3
        ug_m3 = (ppb_value * mol_weight) / STANDARD_MOLAR_VOLUME

        if param_clean == "co":
            # CO standard reporting is mg/m3 (1 mg/m3 = 1000 ug/m3)
            return round(ug_m3 / 1000.0, 4), "mg/m3"

        return round(ug_m3, 3), "µg/m³"

    @classmethod
    def clean_weather_record(cls, envelope_record: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Transform raw Open-Meteo envelope into normalized Silver weather observations.
        """
        station_id = envelope_record.get("station_id", "UNKNOWN")
        lat = round(float(envelope_record.get("latitude", 0.0)), 4)
        lon = round(float(envelope_record.get("longitude", 0.0)), 4)
        raw_payload = envelope_record.get("raw_payload_json") or envelope_record.get("raw_payload", {})
        if isinstance(raw_payload, str):
            raw_payload = json.loads(raw_payload)

        cleaned_rows = []

        # 1. Process 'current' block if present
        current = raw_payload.get("current")
        if current and "temperature_2m" in current:
            ts_utc = cls.normalize_timestamp(current.get("time", envelope_record.get("ingested_at_utc")))
            temp = float(current.get("temperature_2m", 0.0))
            humidity = float(current.get("relative_humidity_2m", 0.0))
            wind_kmh = float(current.get("wind_speed_10m", 0.0))
            wind_mps = round(wind_kmh / 3.6, 2)  # Convert km/h to m/s
            pressure = current.get("surface_pressure")
            precip = float(current.get("precipitation", 0.0))

            # Quality validation
            quality_flag = "VALID"
            if temp < -60.0 or temp > 60.0:
                quality_flag = "FLAGGED_OUTLIER_TEMP"
            elif humidity < 0.0 or humidity > 100.0:
                humidity = max(0.0, min(100.0, humidity))
                quality_flag = "CLAMPED_HUMIDITY"

            obs_id = cls.generate_hash_id(station_id, ts_utc)

            cleaned_rows.append({
                "observation_id": obs_id,
                "station_id": station_id,
                "observation_timestamp_utc": ts_utc,
                "latitude": lat,
                "longitude": lon,
                "temperature_celsius": temp,
                "relative_humidity_pct": humidity,
                "surface_pressure_hpa": float(pressure) if pressure is not None else None,
                "precipitation_mm": max(0.0, precip),
                "wind_speed_mps": max(0.0, wind_mps),
                "wind_direction_deg": current.get("wind_direction_10m"),
                "is_backfill": False,
                "data_quality_flag": quality_flag,
                "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            })

        # 2. Process 'hourly' time-series block if present
        hourly = raw_payload.get("hourly")
        if hourly and "time" in hourly:
            times = hourly.get("time", [])
            temps = hourly.get("temperature_2m", [])
            hums = hourly.get("relative_humidity_2m", [])
            winds = hourly.get("wind_speed_10m", [])
            pressures = hourly.get("surface_pressure", [])
            precips = hourly.get("precipitation", [])

            for i, t_str in enumerate(times):
                ts_utc = cls.normalize_timestamp(t_str)
                temp = float(temps[i]) if i < len(temps) and temps[i] is not None else 0.0
                hum = float(hums[i]) if i < len(hums) and hums[i] is not None else 0.0
                wind_kmh = float(winds[i]) if i < len(winds) and winds[i] is not None else 0.0
                press = float(pressures[i]) if i < len(pressures) and pressures[i] is not None else None
                prec = float(precips[i]) if i < len(precips) and precips[i] is not None else 0.0

                quality_flag = "VALID"
                if temp < -60.0 or temp > 60.0:
                    quality_flag = "FLAGGED_OUTLIER_TEMP"
                hum = max(0.0, min(100.0, hum))

                obs_id = cls.generate_hash_id(station_id, ts_utc)
                cleaned_rows.append({
                    "observation_id": obs_id,
                    "station_id": station_id,
                    "observation_timestamp_utc": ts_utc,
                    "latitude": lat,
                    "longitude": lon,
                    "temperature_celsius": temp,
                    "relative_humidity_pct": hum,
                    "surface_pressure_hpa": press,
                    "precipitation_mm": max(0.0, prec),
                    "wind_speed_mps": round(max(0.0, wind_kmh) / 3.6, 2),
                    "wind_direction_deg": None,
                    "is_backfill": True,
                    "data_quality_flag": quality_flag,
                    "processed_at_utc": datetime.now(timezone.utc).isoformat(),
                })

        return cleaned_rows

    @classmethod
    def clean_air_quality_record(cls, envelope_record: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Transform raw OpenAQ envelope into normalized Silver air quality measurements.
        """
        station_id = envelope_record.get("station_id", "UNKNOWN")
        lat = round(float(envelope_record.get("latitude", 0.0)), 4)
        lon = round(float(envelope_record.get("longitude", 0.0)), 4)
        raw_payload = envelope_record.get("raw_payload_json") or envelope_record.get("raw_payload", {})
        if isinstance(raw_payload, str):
            raw_payload = json.loads(raw_payload)

        results = raw_payload.get("results", [])
        cleaned_measurements = []

        for item in results:
            param_obj = item.get("parameter", {})
            param_name = param_obj.get("name", "unknown").lower().replace(".", "")
            raw_unit = param_obj.get("units", "µg/m³")
            raw_val = float(item.get("value", 0.0))

            # Timestamp extraction from period or datetime
            period = item.get("period", {})
            dt_to = period.get("datetimeTo", {}) if period else {}
            ts_str = dt_to.get("utc") if dt_to else None
            if not ts_str and "datetime" in item:
                dt_obj = item.get("datetime", {})
                ts_str = dt_obj.get("utc") if isinstance(dt_obj, dict) else str(dt_obj)
            ts_utc = cls.normalize_timestamp(ts_str or envelope_record.get("ingested_at_utc"))

            # Unit Standardization (Gas Law Conversion if ppm/ppb)
            norm_val, standard_unit = cls.convert_gas_units(param_name, raw_val, raw_unit)

            # Sensor physics calibration and anomaly detection
            quality_flag = "VALID"
            if norm_val < 0.0:
                if norm_val >= -5.0:
                    norm_val = 0.0  # Clamp minor optical sensor baseline drift
                    quality_flag = "NEGATIVE_BASELINE_CLAMPED"
                else:
                    quality_flag = "MALFUNCTION_REJECTED"
            elif param_name in ("pm25", "pm2.5") and norm_val > 1000.0:
                quality_flag = "EXTREME_OUTLIER"
            elif param_name in ("pm10", "pm1.0") and norm_val > 2000.0:
                quality_flag = "EXTREME_OUTLIER"

            meas_id = cls.generate_hash_id(station_id, param_name, ts_utc)

            cleaned_measurements.append({
                "measurement_id": meas_id,
                "station_id": station_id,
                "parameter_name": param_name,
                "measurement_timestamp_utc": ts_utc,
                "measured_value": norm_val,
                "standard_unit": standard_unit,
                "latitude": lat,
                "longitude": lon,
                "data_quality_flag": quality_flag,
                "processed_at_utc": datetime.now(timezone.utc).isoformat(),
            })

        return cleaned_measurements

    def save_silver_records(self, table_name: str, records: List[Dict[str, Any]]) -> List[Path]:
        """
        Deduplicate and write Silver records to date-partitioned Parquet storage.
        """
        if not records:
            return []

        # Deduplicate on primary key
        pk_field = "observation_id" if "observation_id" in records[0] else "measurement_id"
        ts_field = "observation_timestamp_utc" if "observation_id" in records[0] else "measurement_timestamp_utc"

        deduped = {}
        for r in records:
            deduped[r[pk_field]] = r  # Keeps latest occurrence

        unique_records = list(deduped.values())
        target_dir = self.weather_dir if table_name == "weather" else self.airquality_dir

        # Group by observation date
        grouped = {}
        for r in unique_records:
            date_str = r[ts_field][:10]
            grouped.setdefault(date_str, []).append(r)

        written_paths = []
        for date_str, rows in grouped.items():
            partition_dir = target_dir / f"date={date_str}"
            partition_dir.mkdir(parents=True, exist_ok=True)
            out_file = partition_dir / "silver_batch.parquet"

            # Create PyArrow Table
            table = pa.Table.from_pylist(rows)
            pq.write_table(table, out_file, compression="snappy")
            written_paths.append(out_file)

        return written_paths
