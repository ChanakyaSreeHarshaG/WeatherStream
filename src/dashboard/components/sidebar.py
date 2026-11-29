"""Sidebar Navigation and Branding Component for WeatherStream Dashboard."""

from typing import Tuple
import streamlit as st

PAGES = [
    ("Overview", "🏠"),
    ("Weather", "⛅"),
    ("Air Quality", "🍃"),
    ("City Comparison", "📊"),
    ("Pipeline Health", "🩺"),
]


def render_sidebar() -> str:
    """Render the sidebar with branding, navigation, and system drawers."""
    with st.sidebar:
        # 1. Branding Header
        st.markdown(
            """
            <div style="padding: 10px 0 20px 0; border-bottom: 1px solid #1e293b; margin-bottom: 20px;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span style="font-size: 1.8rem;">🌤️</span>
                    <div>
                        <div style="font-size: 1.2rem; font-weight: 700; color: #f8fafc; letter-spacing: -0.5px;">WeatherStream</div>
                        <div style="font-size: 0.65rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px;">Environmental Intelligence</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 2. Page Navigation Buttons
        st.markdown("<div style='font-size: 0.75rem; text-transform: uppercase; color: #64748b; font-weight: 600; margin-bottom: 10px;'>Navigation</div>", unsafe_allow_html=True)
        
        current_page = st.session_state.get("current_page", "Overview")
        for page_name, icon in PAGES:
            is_active = (current_page == page_name)
            btn_type = "primary" if is_active else "secondary"
            if st.button(f"{icon}  {page_name}", key=f"nav_{page_name}", use_container_width=True, type=btn_type):
                st.session_state["current_page"] = page_name
                st.rerun()

        st.markdown("<div style='margin-top: 30px; border-top: 1px solid #1e293b; padding-top: 15px;'></div>", unsafe_allow_html=True)

        # 3. Settings & About Expanders
        with st.expander("⚙️ Settings"):
            st.caption("Theme: Dark Navy Space Cadet")
            demo_toggle = st.toggle("Force Demo Data Mode", value=st.session_state.get("force_demo", False))
            st.session_state["force_demo"] = demo_toggle

        with st.expander("ℹ️ About"):
            st.caption(
                "**WeatherStream v2.0**\n\n"
                "A real-time environmental lakehouse joining Open-Meteo physics models "
                "with OpenAQ v3 ground telemetry through Apache Kafka, Delta Lake & PostgreSQL 16.\n\n"
                "Zero-Cost Free Tier ($0.00)."
            )

        # 4. Bottom Green Promo Card
        st.markdown(
            """
            <div style="margin-top: 40px; background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 10px; padding: 12px; text-align: center;">
                <span style="font-size: 1.2rem;">🌱</span>
                <div style="font-size: 0.75rem; font-weight: 600; color: #10b981; margin-top: 4px;">Building a Greener Tomorrow with Data</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state.get("current_page", "Overview")
