"""Streamlit In-Memory Cached Provider Wrapper for WeatherStream.

Implements @st.cache_data(ttl=120) to guarantee sub-millisecond rerender latency across all pages.
"""

from typing import Any, Dict, List, Optional
import pandas as pd
import streamlit as st

from src.dashboard.data.base_provider import BaseDashboardDataProvider


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_cities(_inner: BaseDashboardDataProvider) -> List[Dict[str, Any]]:
    return _inner.get_cities()


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_kpis(
    _inner: BaseDashboardDataProvider, city: Optional[str], time_range: str
) -> Dict[str, Any]:
    return _inner.get_kpis(city=city, time_range=time_range)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_temperature_trend(
    _inner: BaseDashboardDataProvider, city: Optional[str], time_range: str, view: str
) -> pd.DataFrame:
    return _inner.get_temperature_trend(city=city, time_range=time_range, view=view)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_air_quality_trend(
    _inner: BaseDashboardDataProvider, city: Optional[str], time_range: str, view: str
) -> pd.DataFrame:
    return _inner.get_air_quality_trend(city=city, time_range=time_range, view=view)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_city_comparison(
    _inner: BaseDashboardDataProvider, metric: str
) -> pd.DataFrame:
    return _inner.get_city_comparison(metric=metric)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_pollutant_breakdown(
    _inner: BaseDashboardDataProvider, city: Optional[str]
) -> Dict[str, Any]:
    return _inner.get_pollutant_breakdown(city=city)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_rainfall_weather(
    _inner: BaseDashboardDataProvider, city: Optional[str], time_range: str
) -> pd.DataFrame:
    return _inner.get_rainfall_weather(city=city, time_range=time_range)


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_map_snapshot(_inner: BaseDashboardDataProvider) -> List[Dict[str, Any]]:
    return _inner.get_map_snapshot()


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_pipeline_health(_inner: BaseDashboardDataProvider) -> Dict[str, Any]:
    return _inner.get_pipeline_health()


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_key_insights(_inner: BaseDashboardDataProvider) -> List[str]:
    return _inner.get_key_insights()


@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_detailed_table(
    _inner: BaseDashboardDataProvider, city: Optional[str], time_range: str
) -> pd.DataFrame:
    return _inner.get_detailed_table(city=city, time_range=time_range)


class CachedDashboardDataProvider(BaseDashboardDataProvider):
    """Wraps any data provider with Streamlit in-memory cache for ultra-fast rerenders."""

    def __init__(self, inner: BaseDashboardDataProvider):
        self.inner = inner

    def is_demo_mode(self) -> bool:
        return self.inner.is_demo_mode()

    def get_cities(self) -> List[Dict[str, Any]]:
        return _cached_get_cities(self.inner)

    def get_kpis(self, city: Optional[str] = None, time_range: str = "Last 30 Days") -> Dict[str, Any]:
        return _cached_get_kpis(self.inner, city, time_range)

    def get_temperature_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        return _cached_get_temperature_trend(self.inner, city, time_range, view)

    def get_air_quality_trend(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days", view: str = "Daily"
    ) -> pd.DataFrame:
        return _cached_get_air_quality_trend(self.inner, city, time_range, view)

    def get_city_comparison(self, metric: str = "Temperature") -> pd.DataFrame:
        return _cached_get_city_comparison(self.inner, metric)

    def get_pollutant_breakdown(self, city: Optional[str] = None) -> Dict[str, Any]:
        return _cached_get_pollutant_breakdown(self.inner, city)

    def get_rainfall_weather(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        return _cached_get_rainfall_weather(self.inner, city, time_range)

    def get_map_snapshot(self) -> List[Dict[str, Any]]:
        return _cached_get_map_snapshot(self.inner)

    def get_pipeline_health(self) -> Dict[str, Any]:
        return _cached_get_pipeline_health(self.inner)

    def get_key_insights(self) -> List[str]:
        return _cached_get_key_insights(self.inner)

    def get_detailed_table(
        self, city: Optional[str] = None, time_range: str = "Last 30 Days"
    ) -> pd.DataFrame:
        return _cached_get_detailed_table(self.inner, city, time_range)
