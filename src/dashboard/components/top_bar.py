"""Top Filter Bar Component matching WeatherStream visual design reference."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple
import streamlit as st


def render_top_bar(cities_list: List[Dict[str, Any]], is_demo_mode: bool) -> Tuple[str, str, str]:
    """Render the top controls: City, Time Range, View, and Live Status."""
    city_names = ["All Cities"] + sorted(list({c["name"] for c in cities_list}))

    col_city, col_time, col_view, col_status = st.columns([1.2, 1.0, 0.9, 1.4])

    with col_city:
        selected_city = st.selectbox(
            "Select City",
            options=city_names,
            index=0,
            key="filter_city",
            label_visibility="visible",
        )

    with col_time:
        selected_time = st.selectbox(
            "Time Range",
            options=["Last 30 Days", "Last 6 Months", "Last 7 Days", "Last 24 Hours"],
            index=0,
            key="filter_time",
            label_visibility="visible",
        )

    with col_view:
        selected_view = st.selectbox(
            "View",
            options=["Daily", "Hourly", "Weekly"],
            index=0,
            key="filter_view",
            label_visibility="visible",
        )

    with col_status:
        now_str = datetime.now(timezone.utc).strftime("%b %d, %Y • %H:%M UTC")
        status_badge = (
            "<span class='status-pill pill-demo'>⚠️ DEMO DATA</span>"
            if is_demo_mode
            else "<span class='status-pill pill-live'>🟢 Live Lakehouse</span>"
        )
        
        st.markdown(
            f"""
            <div style="display: flex; justify-content: flex-end; align-items: center; gap: 10px; height: 100%; padding-top: 25px;">
                {status_badge}
                <span style="font-size: 0.75rem; color: #64748b;">{now_str}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected_city, selected_time, selected_view
