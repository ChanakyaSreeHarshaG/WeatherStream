"""Theme, Color Tokens, and Layout Configuration for WeatherStream Dashboard.

Faithfully implements the dark navy environmental intelligence aesthetic.
"""

from typing import Dict, Any

# Primary Theme Colors
COLOR_BG_DARK = "#0b111e"         # Main page background
COLOR_BG_SIDEBAR = "#0d1527"      # Sidebar background
COLOR_BG_CARD = "#131c31"         # Elevated card containers
COLOR_BG_CARD_HOVER = "#18223c"   # Card hover state
COLOR_BORDER = "#1e293b"          # Card border
COLOR_BORDER_ACCENT = "#2a3b5c"   # Highlighted borders

# Text Colors
COLOR_TEXT_PRIMARY = "#f8fafc"    # Headers and prominent metrics
COLOR_TEXT_SECONDARY = "#94a3b8"  # Labels, subtitles, units
COLOR_TEXT_MUTED = "#64748b"      # Muted timestamps & footnotes

# Domain Metric Accent Colors
COLOR_TEMP = "#f59e0b"            # Temperature (Amber)
COLOR_TEMP_FILL = "rgba(245, 158, 11, 0.15)"
COLOR_HUMIDITY = "#38bdf8"        # Relative Humidity (Sky Blue)
COLOR_HUMIDITY_FILL = "rgba(56, 189, 248, 0.15)"
COLOR_PM25 = "#10b981"            # PM2.5 Air Quality (Emerald Green)
COLOR_PM25_FILL = "rgba(16, 185, 129, 0.15)"
COLOR_PRECIPITATION = "#818cf8"   # Rainfall (Indigo)
COLOR_PRECIPITATION_FILL = "rgba(129, 140, 248, 0.15)"
COLOR_PRESSURE = "#ec4899"        # Surface Pressure (Pink)
COLOR_WIND = "#06b6d4"            # Wind Speed (Cyan)

# AQI Category Bands & Hex Colors
AQI_COLOR_MAP: Dict[str, str] = {
    "Good": "#10b981",            # 0 - 50
    "Moderate": "#eab308",        # 51 - 100
    "Poor": "#f97316",            # 101 - 200
    "Very Poor": "#ef4444",       # 201 - 300
    "Severe": "#881337",          # 301+
    "Hazardous": "#701a75",
}

# Standard Indian Cities Catalog with Coordinates
DEFAULT_INDIAN_CITIES = [
    {"name": "Delhi", "state": "Delhi", "lat": 28.6139, "lon": 77.2090},
    {"name": "Mumbai", "state": "Maharashtra", "lat": 18.9100, "lon": 72.8200},
    {"name": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lon": 77.5946},
    {"name": "Hyderabad", "state": "Telangana", "lat": 17.4559, "lon": 78.4332},
    {"name": "Kolkata", "state": "West Bengal", "lat": 22.4993, "lon": 88.3692},
    {"name": "Chennai", "state": "Tamil Nadu", "lat": 13.0052, "lon": 80.2398},
    {"name": "Ahmedabad", "state": "Gujarat", "lat": 23.0225, "lon": 72.5714},
    {"name": "Jaipur", "state": "Rajasthan", "lat": 26.9124, "lon": 75.7873},
    {"name": "Lucknow", "state": "Uttar Pradesh", "lat": 26.8467, "lon": 80.9462},
    {"name": "Patna", "state": "Bihar", "lat": 25.5941, "lon": 85.1376},
]

# Standard Plotly Dark Layout Template
PLOTLY_DARK_LAYOUT: Dict[str, Any] = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"color": COLOR_TEXT_SECONDARY, "family": "Inter, Segoe UI, sans-serif", "size": 12},
    "margin": {"l": 30, "r": 20, "t": 30, "b": 30},
    "xaxis": {
        "showgrid": True,
        "gridcolor": "#1e293b",
        "zeroline": False,
        "color": COLOR_TEXT_SECONDARY,
    },
    "yaxis": {
        "showgrid": True,
        "gridcolor": "#1e293b",
        "zeroline": False,
        "color": COLOR_TEXT_SECONDARY,
    },
    "hovermode": "x unified",
    "hoverlabel": {
        "bgcolor": "#1e293b",
        "bordercolor": "#334155",
        "font": {"color": COLOR_TEXT_PRIMARY, "size": 12},
    },
}
