"""US EPA Air Quality Index (AQI) Calculation Engine."""

from typing import Any, Dict, List, Optional, Tuple

# EPA Breakpoints: (C_low, C_high, I_low, I_high)
# Concentrations in ug/m3 (except CO in mg/m3)
EPA_BREAKPOINTS: Dict[str, List[Tuple[float, float, int, int]]] = {
    "pm25": [
        (0.0, 12.0, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 500.4, 301, 500),
    ],
    "pm10": [
        (0.0, 54.0, 0, 50),
        (55.0, 154.0, 51, 100),
        (155.0, 254.0, 101, 150),
        (255.0, 354.0, 151, 200),
        (355.0, 424.0, 201, 300),
        (425.0, 604.0, 301, 500),
    ],
    "o3": [
        (0.0, 105.0, 0, 50),
        (106.0, 137.0, 51, 100),
        (138.0, 166.0, 101, 150),
        (167.0, 205.0, 151, 200),
        (206.0, 392.0, 201, 300),
    ],
    "no2": [
        (0.0, 100.0, 0, 50),
        (101.0, 188.0, 51, 100),
        (189.0, 677.0, 101, 150),
        (678.0, 1222.0, 151, 200),
        (1223.0, 2350.0, 201, 300),
    ],
    "so2": [
        (0.0, 92.0, 0, 50),
        (93.0, 196.0, 51, 100),
        (197.0, 485.0, 101, 150),
        (486.0, 797.0, 151, 200),
    ],
    "co": [
        (0.0, 5.0, 0, 50),
        (5.1, 10.8, 51, 100),
        (10.9, 14.2, 101, 150),
        (14.3, 17.6, 151, 200),
        (17.7, 34.8, 201, 300),
    ],
}

AQI_CATEGORIES: List[Tuple[int, int, str, str]] = [
    (0, 50, "Good", "Air quality is satisfactory and poses little or no risk."),
    (51, 100, "Moderate", "Air quality is acceptable; sensitive individuals may experience minor symptoms."),
    (101, 150, "Unhealthy for Sensitive Groups", "General public unlikely to be affected; sensitive groups at risk."),
    (151, 200, "Unhealthy", "Some members of general public may experience health effects."),
    (201, 300, "Very Unhealthy", "Health alert: risk of more serious health effects for everyone."),
    (301, 500, "Hazardous", "Health warning of emergency conditions: everyone is more likely to be affected."),
]


class AQICalculator:
    """Calculates official EPA Air Quality Index sub-indices and overall AQI."""

    @classmethod
    def calculate_sub_aqi(cls, pollutant: str, concentration: float) -> Optional[int]:
        """
        Calculate individual sub-index for a specific pollutant using EPA piecewise linear formula:
        I_p = ((I_hi - I_lo) / (BP_hi - BP_lo)) * (C_p - BP_lo) + I_lo
        """
        pollutant_clean = pollutant.lower().replace(".", "").strip()
        breakpoints = EPA_BREAKPOINTS.get(pollutant_clean)
        if not breakpoints or concentration < 0.0:
            return None

        # Truncate to 1 decimal place per EPA spec
        c_p = round(concentration, 1)

        for bp_lo, bp_hi, i_lo, i_hi in breakpoints:
            if bp_lo <= c_p <= bp_hi:
                aqi = ((i_hi - i_lo) / (bp_hi - bp_lo)) * (c_p - bp_lo) + i_lo
                return int(round(aqi))

        # If above highest breakpoint, cap at 500 (Hazardous)
        if c_p > breakpoints[-1][1]:
            return 500

        return None

    @classmethod
    def get_aqi_category(cls, aqi_value: int) -> Tuple[str, str]:
        """Return the health category name and advisory description for an AQI value."""
        for val_lo, val_hi, cat_name, advisory in AQI_CATEGORIES:
            if val_lo <= aqi_value <= val_hi:
                return cat_name, advisory
        if aqi_value > 500:
            return "Beyond Index (Hazardous)", "Emergency conditions: avoid all outdoor activity."
        return "Unknown", "Insufficient monitoring data."

    @classmethod
    def calculate_overall_aqi(cls, concentrations: Dict[str, float]) -> Dict[str, Any]:
        """
        Compute composite AQI from multiple pollutant concentrations.

        :param concentrations: Dict mapping pollutant code (e.g., 'pm25', 'no2') to concentration.
        :return: Dict containing overall AQI, dominant pollutant, category, and sub-indices.
        """
        sub_indices: Dict[str, int] = {}

        for param, val in concentrations.items():
            if val is not None:
                sub_aqi = cls.calculate_sub_aqi(param, val)
                if sub_aqi is not None:
                    sub_indices[param.lower().replace(".", "")] = sub_aqi

        if not sub_indices:
            return {
                "overall_aqi": None,
                "dominant_pollutant": None,
                "aqi_category": "Insufficient Data",
                "health_advisory": "No valid pollutant readings available.",
                "sub_indices": {},
            }

        # Dominant pollutant is the one producing the highest sub-index
        dominant_param = max(sub_indices, key=sub_indices.get)
        max_aqi = sub_indices[dominant_param]
        category_name, advisory = cls.get_aqi_category(max_aqi)

        return {
            "overall_aqi": max_aqi,
            "dominant_pollutant": dominant_param,
            "aqi_category": category_name,
            "health_advisory": advisory,
            "sub_indices": sub_indices,
        }
