"""Data provider abstraction for WeatherStream dashboard."""

from src.dashboard.data.base_provider import BaseDashboardDataProvider
from src.dashboard.data.demo_provider import DemoDashboardDataProvider
from src.dashboard.data.live_provider import LiveDashboardDataProvider

__all__ = [
    "BaseDashboardDataProvider",
    "LiveDashboardDataProvider",
    "DemoDashboardDataProvider",
]
