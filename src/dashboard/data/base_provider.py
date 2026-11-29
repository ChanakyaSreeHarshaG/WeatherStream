"""Abstract Base Provider for WeatherStream Dashboard Telemetry."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import pandas as pd


class BaseDashboardDataProvider(ABC):
    """Contract for dashboard data access (Live vs Demo)."""

    @abstractmethod
    def is_demo_mode(self) -> bool:
        """Returns True if the provider supplies synthetic demo records."""
        pass

    @abstractmethod
    def get_cities(self) -> List[Dict[str, Any]]:
        """Return registered cities list with metadata."""
        pass

    @abstractmethod
    def get_kpis(self, city: Optional[str] = None, time_range: str = "Last 30 Days") -> Dict[str, Any]:
        """Return 4 high-level KPIs: temperature, humidity, PM2.5, data completeness."""
        pass

    @abstractmethod
    def get_temperature_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        """Return DataFrame with columns: date, temperature, rolling_7d."""
        pass

    @abstractmethod
    def get_air_quality_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        """Return DataFrame with columns: date, pm25, rolling_7d."""
        pass

    @abstractmethod
    def get_city_comparison(self, metric: str = "Temperature") -> pd.DataFrame:
        """Return DataFrame with columns: city, value for multi-city bar chart."""
        pass

    @abstractmethod
    def get_pollutant_breakdown(self, city: Optional[str] = None) -> Dict[str, Any]:
        """Return circular gauges data: pm25, no2, pm10, overall_aqi, aqi_category."""
        pass

    @abstractmethod
    def get_rainfall_weather(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        """Return DataFrame with columns: date, rainfall_mm, humidity_pct."""
        pass

    @abstractmethod
    def get_map_snapshot(self) -> List[Dict[str, Any]]:
        """Return list of cities with lat, lon, city, aqi_value, aqi_category for map."""
        pass

    @abstractmethod
    def get_pipeline_health(self) -> Dict[str, Any]:
        """Return pipeline health status, Medallion stage states, throughput bar values."""
        pass

    @abstractmethod
    def get_key_insights(self) -> List[str]:
        """Return bulleted analytical insights."""
        pass

    @abstractmethod
    def get_detailed_table(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        """Return tabular dataset for drill-down and CSV export."""
        pass
