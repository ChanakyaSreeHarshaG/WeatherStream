"""City Comparison & Cross-Regional Benchmarking Page with CSV Export."""

import plotly.express as px
import streamlit as st

from src.dashboard.config import COLOR_PM25, COLOR_TEMP, PLOTLY_DARK_LAYOUT
from src.dashboard.data.base_provider import BaseDashboardDataProvider


def render_comparison_page(provider: BaseDashboardDataProvider, city: str, time_range: str, view: str) -> None:
    """Render multi-city benchmarking, comparative rankings, and data export."""
    st.markdown("### 📊 Inter-City Benchmarking & Leaderboards")
    st.caption("Cross-regional comparative telemetry across Indian metropolitan centers.")

    df = provider.get_detailed_table(city=None, time_range=time_range)
    if df.empty:
        st.warning("No comparative data available.")
        return

    # Aggregate by City
    city_agg = (
        df.groupby("City")
        .agg({
            "Temperature (°C)": "mean",
            "Humidity (%)": "mean",
            "PM2.5 (µg/m³)": "mean",
            "AQI": "mean",
        })
        .round(1)
        .reset_index()
    )

    col_rank1, col_rank2 = st.columns(2)

    with col_rank1:
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title" style="color: #10b981;">
                    <span>🌱</span>
                    <span>Cleanest Cities (Lowest Mean AQI)</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cleanest = city_agg.sort_values("AQI", ascending=True).head(5)
        fig_clean = px.bar(
            cleanest,
            x="City",
            y="AQI",
            color_discrete_sequence=["#10b981"],
            text="AQI",
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 240})
        fig_clean.update_layout(layout)
        st.plotly_chart(fig_clean, use_container_width=True, config={"displayModeBar": False})

    with col_rank2:
        st.markdown(
            """
            <div class="ws-card">
                <div class="ws-card-title" style="color: #ef4444;">
                    <span>⚠️</span>
                    <span>Most Polluted Cities (Highest Mean AQI)</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        polluted = city_agg.sort_values("AQI", ascending=False).head(5)
        fig_poll = px.bar(
            polluted,
            x="City",
            y="AQI",
            color_discrete_sequence=["#ef4444"],
            text="AQI",
        )
        layout = dict(PLOTLY_DARK_LAYOUT)
        layout.update({"height": 240})
        fig_poll.update_layout(layout)
        st.plotly_chart(fig_poll, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<div style='margin-top: 25px;'></div>", unsafe_allow_html=True)

    # Detailed Table & CSV Export
    st.markdown("#### 📋 Regional Telemetry Records")
    
    col_search, col_dl = st.columns([3, 1])
    with col_search:
        search_query = st.text_input("🔍 Filter by City or Date", placeholder="Type city name...", label_visibility="collapsed")
    with col_dl:
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export CSV",
            data=csv_bytes,
            file_name="weatherstream_telemetry_export.csv",
            mime="text/csv",
            use_container_width=True,
        )

    display_df = df
    if search_query:
        display_df = df[df["City"].str.contains(search_query, case=False, na=False)]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )
