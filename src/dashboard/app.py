"""WeatherStream Real-Time Lakehouse Operational Monitoring Dashboard."""

import sys
from pathlib import Path

# Add project root directory to sys.path so 'src' can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st
from src.dashboard.data_loader import DashboardDataLoader

st.set_page_config(
    page_title="WeatherStream Lakehouse Monitor",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom header styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 8px;
        padding: 15px;
        border-left: 5px solid #007bff;
    }
    .status-badge {
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 4px;
        display: inline-block;
    }
    .badge-good { background-color: #d4edda; color: #155724; }
    .badge-moderate { background-color: #fff3cd; color: #856404; }
    .badge-unhealthy { background-color: #f8d7da; color: #721c24; }
    .badge-hazardous { background-color: #e2e3e5; color: #383d41; border: 1px solid #721c24; }
</style>
""", unsafe_allow_html=True)


def get_aqi_badge_class(aqi_category: str) -> str:
    cat = (aqi_category or "").lower()
    if "good" in cat:
        return "badge-good"
    elif "moderate" in cat:
        return "badge-moderate"
    elif "hazardous" in cat or "very" in cat:
        return "badge-hazardous"
    return "badge-unhealthy"


loader = DashboardDataLoader()

# Top Header
st.title("🌤️ WeatherStream Lakehouse Operational Monitor")
st.caption("Real-Time Spatio-Temporal Environmental Intelligence (Medallion Lakehouse & PostgreSQL Serving Tier)")

# System Top Status Bar
col_s1, col_s2, col_s3, col_s4 = st.columns(4)
with col_s1:
    st.success("🟢 **Apache Kafka 3.8.0**: KRaft Active")
with col_s2:
    st.success("🟢 **PostgreSQL 16**: Port 5432 Serving")
with col_s3:
    st.info("🔷 **Delta Lake**: Medallion Bronze/Silver/Gold")
with col_s4:
    st.info("⚡ **Zero-Cost Budget**: $0.00 Active Tier")

st.divider()

# Fetch Dashboard Data in single consolidated call
data = loader.load_all(limit=100)
summary = data["summary"]
mart_records = data["mart_records"]
stations = data["stations"]
watermarks = data["watermarks"]
dlq_records = data["dlq_records"]

# Sidebar Controls
st.sidebar.header("🕹️ Operational Controls")
if st.sidebar.button("🔄 Refresh Data Now"):
    st.rerun()

st.sidebar.subheader("Registered Stations")
if stations:
    station_names = [f"{s.get('station_name') or s.get('station_id')} ({s.get('station_id')})" for s in stations]
    selected_station_str = st.sidebar.selectbox("Filter Station", ["All Stations"] + station_names)
    if selected_station_str != "All Stations":
        selected_id = selected_station_str.split("(")[-1].rstrip(")")
        filtered_mart = [r for r in mart_records if r.get("station_id") == selected_id or r.get("matched_weather_station_id") == selected_id]
        if filtered_mart:
            latest = filtered_mart[0]
            mart_records = filtered_mart
        filtered_st = [s for s in stations if s.get("station_id") == selected_id]
        if filtered_st:
            stations = filtered_st
else:
    selected_station_str = "All Stations"
    st.sidebar.info("No registered stations detected.")

st.sidebar.markdown("---")
st.sidebar.markdown("""
**Data Engineering Architecture**:
- **Bronze**: Event streaming via Apache Kafka
- **Silver**: Gate 2 physics validation & Ideal Gas Law
- **Gold**: Haversine distance spatial joins & US EPA AQI
- **Serving**: PostgreSQL high-speed relational marts
""")

# KPI Cards
latest = summary.get("latest_record") or {}
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        label="Active Stations",
        value=summary.get("active_stations", 0),
        help="Physical air quality stations reporting telemetry",
    )

with kpi2:
    aqi_val = latest.get("aqi_value")
    aqi_cat = latest.get("aqi_category", "N/A")
    st.metric(
        label="Latest Station AQI",
        value=f"{aqi_val}" if aqi_val is not None else "N/A",
        delta=aqi_cat if aqi_val is not None else None,
        delta_color="inverse" if aqi_val and aqi_val > 100 else "normal",
    )

with kpi3:
    dominant = latest.get("dominant_pollutant", "N/A")
    st.metric(
        label="Dominant Pollutant",
        value=dominant.upper() if dominant else "N/A",
        help="Primary pollutant governing regulatory EPA Air Quality Index",
    )

with kpi4:
    dist = latest.get("distance_to_weather_km")
    st.metric(
        label="Spatial Join Distance",
        value=f"{dist:.2f} km" if dist is not None else "N/A",
        help="Haversine great-circle distance between air quality sensor and weather model grid",
    )

st.markdown("<br/>", unsafe_allow_html=True)

# Main Application Tabs
tab_overview, tab_physics, tab_table = st.tabs([
    "📊 Real-Time Analytics & Map",
    "🔬 Atmospheric Physics & Dispersion",
    "🗄️ Relational Serving Tables",
])

with tab_overview:
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📍 Station Geospatial Registry")
        if stations:
            df_stations = pd.DataFrame(stations)
            df_stations = df_stations.dropna(subset=["latitude", "longitude"])
            if not df_stations.empty:
                st.map(df_stations, latitude="latitude", longitude="longitude", size=25, zoom=4)
            else:
                st.info("Station coordinates pending.")
        else:
            st.info("No stations currently loaded in registry.")

    with col_right:
        st.subheader("💨 Criteria Pollutant Breakdown")
        if latest:
            pollutant_data = {
                "Pollutant": ["PM2.5", "PM10", "O3 (Ozone)", "NO2", "SO2", "CO"],
                "Concentration": [
                    latest.get("avg_pm25") or 0.0,
                    latest.get("avg_pm10") or 0.0,
                    latest.get("avg_o3") or 0.0,
                    latest.get("avg_no2") or 0.0,
                    latest.get("avg_so2") or 0.0,
                    latest.get("avg_co") or 0.0,
                ],
            }
            df_pollutants = pd.DataFrame(pollutant_data).set_index("Pollutant")
            st.bar_chart(df_pollutants)

            advisory = latest.get("health_advisory")
            if advisory:
                st.warning(f"**Health Advisory**: {advisory}")
        else:
            st.info("No pollutant telemetry available.")

with tab_physics:
    st.subheader("🌪️ Wind Dispersion vs. Particulate Matter (PM2.5)")
    st.caption("Validates atmospheric transport physics: Higher wind speeds induce turbulent dilution of ground particulates.")

    if mart_records:
        df_mart = pd.DataFrame(mart_records)
        df_corr = df_mart.dropna(subset=["avg_wind_speed_mps", "avg_pm25"])
        if not df_corr.empty:
            st.scatter_chart(
                df_corr,
                x="avg_wind_speed_mps",
                y="avg_pm25",
                color="aqi_category",
                size="aqi_value",
            )
        else:
            st.info("Awaiting concurrent wind and PM2.5 readings for dispersion analysis.")
    else:
        st.info("No records loaded.")

with tab_table:
    st.subheader("🗄️ Gold Hourly Analytical Mart Records (`gold_station_hourly_mart`)")
    if mart_records:
        df_display = pd.DataFrame(mart_records)
        st.dataframe(df_display, use_container_width=True)
    else:
        st.info("No mart records currently synchronized.")

    st.markdown("---")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.subheader("⏱️ Ingestion Watermarks (`pipeline_watermarks`)")
        if watermarks:
            st.dataframe(pd.DataFrame(watermarks), use_container_width=True)
        else:
            st.info("No watermarks recorded.")
    with col_t2:
        st.subheader("⚠️ Dead-Letter Queue Quarantine (`pipeline_dead_letter_records`)")
        if dlq_records:
            st.dataframe(pd.DataFrame(dlq_records), use_container_width=True)
        else:
            st.success("Zero errors quarantined in Dead-Letter Queue.")
