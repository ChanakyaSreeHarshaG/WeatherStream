"""Demo Data Provider for WeatherStream Dashboard.

Supplies high-fidelity deterministic sample telemetry for UI prototyping and offline usage.
All data is explicitly marked as synthetic DEMO DATA.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from src.dashboard.config import DEFAULT_INDIAN_CITIES
from src.dashboard.data.base_provider import BaseDashboardDataProvider


class DemoDashboardDataProvider(BaseDashboardDataProvider):
    """Generates high-fidelity demonstration telemetry matching design specifications."""

    def is_demo_mode(self) -> bool:
        return True

    def get_cities(self) -> List[Dict[str, Any]]:
        return DEFAULT_INDIAN_CITIES

    def get_kpis(self, city: Optional[str] = None, time_range: str = "Last 30 Days") -> Dict[str, Any]:
        return {
            "avg_temp_c": 28.4,
            "temp_delta": "+1.8°C vs previous",
            "avg_humidity_pct": 67.0,
            "humidity_delta": "-2% vs previous",
            "avg_pm25": 34.8,
            "pm25_delta": "-8% vs previous",
            "data_completeness_pct": 96.8,
            "completeness_status": "Excellent",
        }

    def get_temperature_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        if "6 Month" in time_range or view == "Monthly":
            month_names = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
            dates = [datetime(2026, m, 1, tzinfo=timezone.utc) for m in range(6, 12)]
            base_temp = 30.5 if not city else (33.4 if city == "Delhi" else 28.0)
            monthly_temps = [base_temp, base_temp - 2.0, base_temp - 2.5, base_temp - 2.2, base_temp - 3.5, base_temp - 6.0]
            df = pd.DataFrame({
                "date": month_names,
                "timestamp": dates,
                "temperature": [round(t, 1) for t in monthly_temps],
            })
            df["rolling_7d"] = df["temperature"].rolling(window=3, min_periods=1).mean().round(1)
            return df

        now = datetime.now(timezone.utc)
        days = 30 if "30" in time_range else (7 if "7" in time_range else 1)
        dates = [now - timedelta(days=d) for d in reversed(range(days))]

        np.random.seed(42)
        base_temp = 28.0 if not city else (33.0 if city == "Ahmedabad" else 28.4)
        temps = [round(base_temp + float(np.sin(i / 3.0) * 2.5 + np.random.uniform(-1.0, 1.0)), 1) for i in range(days)]
        
        # Calculate 7-day rolling average
        df = pd.DataFrame({
            "date": [d.strftime("%b %d") for d in dates],
            "timestamp": dates,
            "temperature": temps,
        })
        df["rolling_7d"] = df["temperature"].rolling(window=7, min_periods=1).mean().round(1)
        return df

    def get_air_quality_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        if "6 Month" in time_range or view == "Monthly":
            month_names = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
            dates = [datetime(2026, m, 1, tzinfo=timezone.utc) for m in range(6, 12)]
            base_pm = 20.0 if not city else (27.2 if city == "Delhi" else 18.7)
            # Monsoon dip in Jul-Aug, spike in Oct-Nov
            monthly_pm = [base_pm, base_pm - 1.7, base_pm - 0.4, base_pm + 10.6, base_pm + 45.6, base_pm + 87.7]
            df = pd.DataFrame({
                "date": month_names,
                "timestamp": dates,
                "pm25": [round(p, 1) for p in monthly_pm],
            })
            df["rolling_7d"] = df["pm25"].rolling(window=3, min_periods=1).mean().round(1)
            return df

        now = datetime.now(timezone.utc)
        days = 30 if "30" in time_range else (7 if "7" in time_range else 1)
        dates = [now - timedelta(days=d) for d in reversed(range(days))]

        np.random.seed(101)
        base_pm = 35.0 if not city else (85.0 if city == "Delhi" else 34.8)
        pm25 = [max(12.0, round(base_pm + float(np.cos(i / 2.5) * 14.0 + np.random.uniform(-4.0, 4.0)), 1)) for i in range(days)]

        df = pd.DataFrame({
            "date": [d.strftime("%b %d") for d in dates],
            "timestamp": dates,
            "pm25": pm25,
        })
        df["rolling_7d"] = df["pm25"].rolling(window=7, min_periods=1).mean().round(1)
        return df

    def get_city_comparison(self, metric: str = "Temperature") -> pd.DataFrame:
        if metric == "Temperature":
            data = [
                {"city": "Ahmedabad", "value": 34.2, "unit": "°C"},
                {"city": "Jaipur", "value": 32.1, "unit": "°C"},
                {"city": "Delhi", "value": 31.3, "unit": "°C"},
                {"city": "Chennai", "value": 30.8, "unit": "°C"},
                {"city": "Hyderabad", "value": 29.4, "unit": "°C"},
            ]
        elif metric == "PM2.5":
            data = [
                {"city": "Delhi", "value": 91.4, "unit": "µg/m³"},
                {"city": "Patna", "value": 78.2, "unit": "µg/m³"},
                {"city": "Kolkata", "value": 64.5, "unit": "µg/m³"},
                {"city": "Mumbai", "value": 42.1, "unit": "µg/m³"},
                {"city": "Bengaluru", "value": 24.8, "unit": "µg/m³"},
            ]
        else:  # Humidity
            data = [
                {"city": "Kolkata", "value": 78.0, "unit": "%"},
                {"city": "Chennai", "value": 74.0, "unit": "%"},
                {"city": "Mumbai", "value": 71.0, "unit": "%"},
                {"city": "Bengaluru", "value": 62.0, "unit": "%"},
                {"city": "Jaipur", "value": 38.0, "unit": "%"},
            ]
        return pd.DataFrame(data)

    def get_pollutant_breakdown(self, city: Optional[str] = None) -> Dict[str, Any]:
        return {
            "pm25": 34.8,
            "no2": 68.2,
            "pm10": 18.4,
            "aqi": 78,
            "aqi_category": "Moderate",
        }

    def get_rainfall_weather(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        if "6 Month" in time_range:
            month_names = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
            dates = [datetime(2026, m, 1, tzinfo=timezone.utc) for m in range(6, 12)]
            rainfall = [907.7, 2696.4, 1734.0, 1113.1, 695.7, 301.7]
            humidity = [64.6, 75.8, 79.0, 74.7, 69.5, 68.4]
            return pd.DataFrame({
                "date": month_names,
                "timestamp": dates,
                "rainfall_mm": rainfall,
                "humidity_pct": humidity,
            })

        now = datetime.now(timezone.utc)
        days = 30 if "30" in time_range else (7 if "7" in time_range else 1)
        dates = [now - timedelta(days=d) for d in reversed(range(days))]

        np.random.seed(88)
        rainfall = [round(max(0.0, float(np.random.exponential(1.5) if i % 4 == 0 else 0.0)), 1) for i in range(days)]
        humidity = [round(60.0 + float(np.sin(i / 3.0) * 12.0 + np.random.uniform(-3.0, 3.0)), 1) for i in range(days)]

        return pd.DataFrame({
            "date": [d.strftime("%b %d") for d in dates],
            "timestamp": dates,
            "rainfall_mm": rainfall,
            "humidity_pct": humidity,
        })

    def get_map_snapshot(self) -> List[Dict[str, Any]]:
        return [
            {"city": "Delhi", "state": "Delhi", "lat": 28.6139, "lon": 77.2090, "aqi": 215, "category": "Very Poor"},
            {"city": "Mumbai", "state": "Maharashtra", "lat": 18.9100, "lon": 72.8200, "aqi": 95, "category": "Moderate"},
            {"city": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lon": 77.5946, "aqi": 48, "category": "Good"},
            {"city": "Hyderabad", "state": "Telangana", "lat": 17.4559, "lon": 78.4332, "aqi": 82, "category": "Moderate"},
            {"city": "Kolkata", "state": "West Bengal", "lat": 22.4993, "lon": 88.3692, "aqi": 142, "category": "Poor"},
            {"city": "Chennai", "state": "Tamil Nadu", "lat": 13.0052, "lon": 80.2398, "aqi": 68, "category": "Moderate"},
            {"city": "Ahmedabad", "state": "Gujarat", "lat": 23.0225, "lon": 72.5714, "aqi": 110, "category": "Poor"},
            {"city": "Jaipur", "state": "Rajasthan", "lat": 26.9124, "lon": 75.7873, "aqi": 135, "category": "Poor"},
            {"city": "Lucknow", "state": "Uttar Pradesh", "lat": 26.8467, "lon": 80.9462, "aqi": 185, "category": "Poor"},
            {"city": "Patna", "state": "Bihar", "lat": 25.5941, "lon": 85.1376, "aqi": 220, "category": "Very Poor"},
        ]

    def get_pipeline_health(self) -> Dict[str, Any]:
        return {
            "status": "All Systems Operational",
            "stages": [
                {"name": "Data Ingestion (Bronze)", "status": "Operational", "active": True},
                {"name": "Data Processing (Silver)", "status": "Operational", "active": True},
                {"name": "Analytics Ready (Gold)", "status": "Operational", "active": True},
            ],
            "throughput": [24, 38, 45, 62, 78, 89, 95],
        }

    def get_key_insights(self) -> List[str]:
        return [
            "Ahmedabad recorded the highest temperature (38.5°C)",
            "Delhi has the highest PM2.5 levels (91.4 µg/m³)",
            "Air quality remains Good to Moderate across southern stations",
        ]

    def get_detailed_table(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        now = datetime.now(timezone.utc)
        records = []
        target_cities = [city] if city and city != "All Cities" else [c["name"] for c in DEFAULT_INDIAN_CITIES]
        
        np.random.seed(55)
        for c in target_cities:
            for day_offset in range(7):
                obs_time = now - timedelta(days=day_offset)
                temp = round(28.0 + np.random.uniform(-3.0, 5.0), 1)
                humidity = round(65.0 + np.random.uniform(-15.0, 15.0), 1)
                pm25 = round(40.0 + np.random.uniform(-20.0, 60.0), 1)
                pm10 = round(pm25 * 1.8 + np.random.uniform(-5.0, 10.0), 1)
                aqi = int(pm25 * 1.6 + 10)
                category = "Good" if aqi <= 50 else ("Moderate" if aqi <= 100 else ("Poor" if aqi <= 200 else "Very Poor"))
                records.append({
                    "Observation Time": obs_time.strftime("%Y-%m-%d %H:00 UTC"),
                    "City": c,
                    "Temperature (°C)": temp,
                    "Humidity (%)": humidity,
                    "PM2.5 (µg/m³)": pm25,
                    "PM10 (µg/m³)": pm10,
                    "AQI": aqi,
                    "Category": category,
                    "DataSource": "Synthetic Demo Engine",
                })
        return pd.DataFrame(records)
