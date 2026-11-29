"""Gold Layer Spatio-Temporal Aggregator & Analytical Mart Generator."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import pyarrow as pa
import pyarrow.parquet as pq

from src.transformers.aqi_calculator import AQICalculator
from src.transformers.spatial_joiner import SpatialJoiner


class GoldAggregator:
    """Combines Silver weather and air quality observations into curated analytical marts."""

    def __init__(self, gold_base_dir: Union[str, Path] = "./data/gold"):
        self.gold_base_dir = Path(gold_base_dir)
        self.hourly_mart_dir = self.gold_base_dir / "hourly_mart"

    @staticmethod
    def truncate_to_hour(ts_iso: str) -> str:
        """Truncate ISO UTC timestamp to top of the hour."""
        dt = datetime.fromisoformat(ts_iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:00:00+00:00")

    def build_hourly_mart(
        self,
        weather_records: List[Dict[str, Any]],
        air_quality_records: List[Dict[str, Any]],
        max_distance_km: float = 50.0,
    ) -> List[Dict[str, Any]]:
        """
        Produce unified Gold hourly mart rows by spatially joining weather & air quality.
        """
        # 1. Build Spatial Crosswalk
        # Extract station coordinates
        weather_stations: Dict[str, Tuple[float, float]] = {}
        for w in weather_records:
            st_id = w.get("station_id")
            if st_id and "latitude" in w and "longitude" in w:
                weather_stations[st_id] = (float(w["latitude"]), float(w["longitude"]))

        aq_stations: Dict[str, Tuple[float, float]] = {}
        for aq in air_quality_records:
            st_id = aq.get("station_id")
            if st_id and "latitude" in aq and "longitude" in aq:
                aq_stations[st_id] = (float(aq["latitude"]), float(aq["longitude"]))

        crosswalk = SpatialJoiner.build_spatial_crosswalk(
            airquality_stations=aq_stations,
            weather_stations=weather_stations,
            max_distance_km=max_distance_km,
        )

        # 2. Index Weather by (station_id, hour_str)
        weather_by_hour: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
        for w in weather_records:
            st_id = w.get("station_id", "")
            hour_str = self.truncate_to_hour(w.get("observation_timestamp_utc", ""))
            weather_by_hour.setdefault((st_id, hour_str), []).append(w)

        # 3. Index Air Quality by (station_id, hour_str, parameter)
        aq_by_hour: Dict[Tuple[str, str], Dict[str, List[float]]] = {}
        for aq in air_quality_records:
            st_id = aq.get("station_id", "")
            hour_str = self.truncate_to_hour(aq.get("measurement_timestamp_utc", ""))
            param = aq.get("parameter_name", "").lower().replace(".", "")
            val = aq.get("measured_value")

            if val is not None and aq.get("data_quality_flag") != "MALFUNCTION_REJECTED":
                station_dict = aq_by_hour.setdefault((st_id, hour_str), {})
                station_dict.setdefault(param, []).append(float(val))

        # 4. Generate Joined Gold Rows for every Air Quality Station-Hour
        gold_rows: List[Dict[str, Any]] = []

        for (aq_st_id, hour_str), param_dict in aq_by_hour.items():
            # Averages per pollutant
            mean_concentrations: Dict[str, float] = {}
            for param, vals in param_dict.items():
                mean_concentrations[param] = round(sum(vals) / len(vals), 2)

            # Compute AQI
            aqi_res = AQICalculator.calculate_overall_aqi(mean_concentrations)

            # Look up nearest weather station
            meta = crosswalk.get(aq_st_id, {})
            matched_w_id = meta.get("matched_weather_station_id")
            distance_km = meta.get("distance_km")

            # Look up matched weather observation
            w_obs_list = weather_by_hour.get((matched_w_id, hour_str), []) if matched_w_id else []
            avg_temp = None
            avg_wind = None
            avg_humidity = None
            avg_pressure = None
            total_precip = None

            if w_obs_list:
                temps = [r["temperature_celsius"] for r in w_obs_list if r.get("temperature_celsius") is not None]
                winds = [r["wind_speed_mps"] for r in w_obs_list if r.get("wind_speed_mps") is not None]
                hums = [r["relative_humidity_pct"] for r in w_obs_list if r.get("relative_humidity_pct") is not None]
                pressures = [r["surface_pressure_hpa"] for r in w_obs_list if r.get("surface_pressure_hpa") is not None]
                precips = [r["precipitation_mm"] for r in w_obs_list if r.get("precipitation_mm") is not None]

                avg_temp = round(sum(temps) / len(temps), 2) if temps else None
                avg_wind = round(sum(winds) / len(winds), 2) if winds else None
                avg_humidity = round(sum(hums) / len(hums), 2) if hums else None
                avg_pressure = round(sum(pressures) / len(pressures), 2) if pressures else None
                total_precip = round(sum(precips), 2) if precips else 0.0

            gold_rows.append({
                "station_id": aq_st_id,
                "observation_hour_utc": hour_str,
                "latitude": meta.get("aq_latitude"),
                "longitude": meta.get("aq_longitude"),
                "matched_weather_station_id": matched_w_id,
                "distance_to_weather_km": distance_km,
                "avg_temperature_c": avg_temp,
                "avg_wind_speed_mps": avg_wind,
                "avg_relative_humidity_pct": avg_humidity,
                "surface_pressure_hpa": avg_pressure,
                "total_precipitation_mm": total_precip,
                "avg_pm25": mean_concentrations.get("pm25"),
                "avg_pm10": mean_concentrations.get("pm10"),
                "avg_o3": mean_concentrations.get("o3"),
                "avg_no2": mean_concentrations.get("no2"),
                "avg_so2": mean_concentrations.get("so2"),
                "avg_co": mean_concentrations.get("co"),
                "aqi_value": aqi_res.get("overall_aqi"),
                "aqi_category": aqi_res.get("aqi_category"),
                "dominant_pollutant": aqi_res.get("dominant_pollutant"),
                "health_advisory": aqi_res.get("health_advisory"),
                "aggregated_at_utc": datetime.now(timezone.utc).isoformat(),
            })

        return gold_rows

    def save_gold_hourly_mart(self, rows: List[Dict[str, Any]]) -> List[Path]:
        """Save Gold hourly mart rows to date-partitioned Snappy Parquet files."""
        if not rows:
            return []

        # Group by observation date
        grouped: Dict[str, List[Dict[str, Any]]] = {}
        for r in rows:
            date_str = r["observation_hour_utc"][:10]
            grouped.setdefault(date_str, []).append(r)

        written_paths = []
        for date_str, partition_rows in grouped.items():
            partition_dir = self.hourly_mart_dir / f"date={date_str}"
            partition_dir.mkdir(parents=True, exist_ok=True)
            out_file = partition_dir / "gold_hourly_mart.parquet"

            table = pa.Table.from_pylist(partition_rows)
            pq.write_table(table, out_file, compression="snappy")
            written_paths.append(out_file)

        return written_paths
