"""WeatherStream Environmental Intelligence Platform.

Main Streamlit application entrypoint adhering to the dark navy visual design reference.
"""

import os
import sys
from pathlib import Path

# Add project root directory to sys.path so 'src' can be imported reliably
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from src.dashboard.components.footer import render_footer
from src.dashboard.components.sidebar import render_sidebar
from src.dashboard.components.top_bar import render_top_bar
from src.dashboard.data.base_provider import BaseDashboardDataProvider
from src.dashboard.data.cached_provider import CachedDashboardDataProvider
from src.dashboard.data.demo_provider import DemoDashboardDataProvider
from src.dashboard.data.live_provider import LiveDashboardDataProvider
from src.dashboard.pages.air_quality import render_air_quality_page
from src.dashboard.pages.comparison import render_comparison_page
from src.dashboard.pages.health import render_health_page
from src.dashboard.pages.overview import render_overview_page
from src.dashboard.pages.weather import render_weather_page
from src.dashboard.styles import apply_custom_styles

st.set_page_config(
    page_title="WeatherStream — Environmental Intelligence Platform",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 1. Apply dark navy theme CSS
apply_custom_styles()


def resolve_data_provider() -> BaseDashboardDataProvider:
    """Resolve active provider based on database availability and user preference."""
    force_demo = st.session_state.get("force_demo", False)
    if force_demo:
        return CachedDashboardDataProvider(DemoDashboardDataProvider())

    try:
        live = LiveDashboardDataProvider()
        cities = live.get_cities()
        if cities:
            return CachedDashboardDataProvider(live)
    except Exception:
        pass

    return CachedDashboardDataProvider(DemoDashboardDataProvider())


# 2. Render Sidebar Navigation & Logo
current_page = render_sidebar()

# 3. Resolve Telemetry Data Provider (Live Lakehouse vs Demo Mode)
provider = resolve_data_provider()
is_demo = provider.is_demo_mode()
cities = provider.get_cities()

# 4. Render Top Filter Controls (City, Time Range, View, Live Status)
selected_city, selected_time, selected_view = render_top_bar(cities, is_demo)

# 5. Route to Active Page Module
if current_page == "Overview":
    render_overview_page(provider, selected_city, selected_time, selected_view)
elif current_page == "Weather":
    render_weather_page(provider, selected_city, selected_time, selected_view)
elif current_page == "Air Quality":
    render_air_quality_page(provider, selected_city, selected_time, selected_view)
elif current_page == "City Comparison":
    render_comparison_page(provider, selected_city, selected_time, selected_view)
elif current_page == "Pipeline Health":
    render_health_page(provider, selected_city, selected_time, selected_view)
else:
    render_overview_page(provider, selected_city, selected_time, selected_view)

# 6. Render Standardized Footer with Source Attribution
render_footer()
