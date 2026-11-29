"""Footer Component for WeatherStream Dashboard."""

import streamlit as st


def render_footer() -> None:
    """Render the standardized dashboard footer with source attributions."""
    st.markdown("<div style='margin-top: 40px; border-top: 1px solid #1e293b; padding-top: 20px;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 1.1rem; color: #10b981;">🍃</span>
                <span style="font-weight: 600; color: #f8fafc; font-size: 0.85rem;">WeatherStream</span>
                <span style="color: #64748b; font-size: 0.85rem;">— Real-time insights for a cleaner, healthier India.</span>
            </div>
            <div style="font-size: 0.75rem; color: #64748b; margin-top: 4px;">
                Telemetry Sources: Open-Meteo Global Physics & OpenAQ v3 Ground Stations (CPCB/SPCBs). Free Tier ($0.00).
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown(
            """
            <div style="text-align: right; font-size: 0.8rem; color: #94a3b8;">
                Powered by <b>Python</b> • <b>Streamlit</b> • <b>Plotly</b> • <b>Delta Lake</b>
                <br>
                <a href="https://github.com/ChanakyaSreeHarshaG/WeatherStream" target="_blank" style="color: #38bdf8; text-decoration: none; font-size: 0.75rem;">GitHub Repository ↗</a>
            </div>
            """,
            unsafe_allow_html=True,
        )
