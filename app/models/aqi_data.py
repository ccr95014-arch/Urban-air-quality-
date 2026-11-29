"""
AQI Presets and Diurnal Winter Inversion Curves for Major Smog-Prone Urban Regions.
"""

from typing import Any

# Diurnal temperature inversion coefficients
# In winter, thermal inversions trap surface emissions severely between midnight and 9:30 AM.
# Solar convection peaks between 12:30 PM and 3:30 PM, creating the safest window for ventilation.
DIURNAL_HOURLY_INVERSION_CURVE = [
    {"hour": 0, "label": "12 AM", "factor": 1.25, "phase": "Trapped Cooling", "safety": "Avoid Outdoor Exposure"},
    {"hour": 2, "label": "02 AM", "factor": 1.30, "phase": "Severe Inversion", "safety": "Seal Windows / Run Purifier"},
    {"hour": 4, "label": "04 AM", "factor": 1.38, "phase": "Nocturnal Peak", "safety": "High Risk Zone"},
    {
        "hour": 6,
        "label": "06 AM",
        "factor": 1.48,
        "phase": "Morning Peak Inversion",
        "safety": "STRICT INDOORS - Do NOT Jog",
    },
    {
        "hour": 8,
        "label": "08 AM",
        "factor": 1.42,
        "phase": "Morning Rush Inversion",
        "safety": "School Commute N95 Mandatory",
    },
    {
        "hour": 10,
        "label": "10 AM",
        "factor": 1.15,
        "phase": "Solar Warming Begins",
        "safety": "Inversion Layer Lifting",
    },
    {"hour": 12, "label": "12 PM", "factor": 0.75, "phase": "Convective Mixing", "safety": "Safest Activity Period"},
    {
        "hour": 14,
        "label": "02 PM",
        "factor": 0.65,
        "phase": "Maximum Diurnal Clearance",
        "safety": "OPTIMAL WINDOW: 15-min Cross-Ventilation",
    },
    {"hour": 16, "label": "04 PM", "factor": 0.85, "phase": "Early Twilight Descent", "safety": "Close All Windows"},
    {
        "hour": 18,
        "label": "06 PM",
        "factor": 1.20,
        "phase": "Evening Rush Peak",
        "safety": "Avoid High-Traffic Corridors",
    },
    {
        "hour": 20,
        "label": "08 PM",
        "factor": 1.32,
        "phase": "Night Trapping Resumes",
        "safety": "Activate Bedroom Filters",
    },
    {
        "hour": 22,
        "label": "10 PM",
        "factor": 1.28,
        "phase": "Thermal Cap Formed",
        "safety": "Damp Mop Bedroom Before Sleep",
    },
]

CITY_AQI_PRESETS: dict[str, dict[str, Any]] = {
    "Delhi-NCR": {
        "country": "India",
        "current_aqi": 428,
        "pm25": 385.0,
        "pm10": 512.0,
        "category": "Severe+",
        "primary_pollutants": [
            "Biomass / Stubble Residue",
            "Vehicular Exhaust",
            "Construction Dust",
            "Thermal Inversion",
        ],
        "temp_c": 13,
        "humidity_pct": 82,
        "wind_speed_kmh": 3.5,
        "advisory": "Hazardous boundary layer entrapment. Close all drafts. Vulnerable individuals must remain strictly indoors with mechanical filtration.",
    },
    "Lahore": {
        "country": "Pakistan",
        "current_aqi": 465,
        "pm25": 412.0,
        "pm10": 580.0,
        "category": "Hazardous",
        "primary_pollutants": ["Crop Residue", "Brick Kilns", "Low-grade Diesel Fuel", "Winter Fog"],
        "temp_c": 12,
        "humidity_pct": 88,
        "wind_speed_kmh": 2.8,
        "advisory": "Critical toxic smog cloud. High risk of acute pulmonary irritation. Eye stinging reported across city center.",
    },
    "Beijing": {
        "country": "China",
        "current_aqi": 185,
        "pm25": 115.0,
        "pm10": 172.0,
        "category": "Unhealthy",
        "primary_pollutants": ["Coal Heating", "Regional Industrial Plumes", "Winter Inversion"],
        "temp_c": -2,
        "humidity_pct": 45,
        "wind_speed_kmh": 7.0,
        "advisory": "Yellow alert. Mask up during outdoor transit. Moderate indoor air filtration advised.",
    },
    "Mumbai": {
        "country": "India",
        "current_aqi": 215,
        "pm25": 128.0,
        "pm10": 240.0,
        "category": "Very Poor",
        "primary_pollutants": ["Coastal Construction", "Heavy Traffic", "Maritime Bunker Fuel"],
        "temp_c": 26,
        "humidity_pct": 70,
        "wind_speed_kmh": 8.5,
        "advisory": "Persistent haze over coastal and eastern suburbs. Limit high-intensity cardio outdoors.",
    },
    "Milan": {
        "country": "Italy",
        "current_aqi": 162,
        "pm25": 78.0,
        "pm10": 105.0,
        "category": "Unhealthy for Sensitive Groups",
        "primary_pollutants": ["Po Valley Inversion", "Wood Pellet Stoves", "Diesel Fleet"],
        "temp_c": 4,
        "humidity_pct": 85,
        "wind_speed_kmh": 4.0,
        "advisory": "Valley basin trapping particulate matter. Sensitive individuals should use air purifiers.",
    },
    "Los Angeles (Central Basin)": {
        "country": "USA",
        "current_aqi": 128,
        "pm25": 46.0,
        "pm10": 72.0,
        "category": "Moderate / Sensitive Risk",
        "primary_pollutants": ["Freeway Particulates", "Stagnant Marine Layer"],
        "temp_c": 16,
        "humidity_pct": 60,
        "wind_speed_kmh": 6.2,
        "advisory": "Moderate basin ozone and fine PM buildup. Asthmatics keep inhalers accessible.",
    },
}


# Constants for AQI projection bounds and thresholds
MIN_PROJECTED_AQI = 25
MAX_PROJECTED_AQI = 850
AQI_SEVERE_PLUS_THRESHOLD = 400
AQI_SEVERE_THRESHOLD = 300
AQI_VERY_POOR_THRESHOLD = 200
AQI_MODERATE_THRESHOLD = 100


def _classify_forecast_severity(projected: int) -> tuple[str, str]:
    """Returns (status_label, hex_color) corresponding to projected AQI level."""
    if projected > AQI_SEVERE_PLUS_THRESHOLD:
        return "Severe+", "#7f1d1d"
    if projected > AQI_SEVERE_THRESHOLD:
        return "Severe", "#ef4444"
    if projected > AQI_VERY_POOR_THRESHOLD:
        return "Very Poor", "#f97316"
    if projected > AQI_MODERATE_THRESHOLD:
        return "Moderate / Poor", "#eab308"
    return "Good", "#10b981"


def get_hourly_forecast(base_aqi: int) -> list[dict[str, Any]]:
    """Calculates 24-hour diurnal AQI curve based on winter thermal inversion mechanics."""
    forecast = []
    for point in DIURNAL_HOURLY_INVERSION_CURVE:
        raw_projected = int(base_aqi * point["factor"])
        projected = max(MIN_PROJECTED_AQI, min(MAX_PROJECTED_AQI, raw_projected))
        status, color = _classify_forecast_severity(projected)

        forecast.append(
            {
                "hour": point["hour"],
                "label": point["label"],
                "aqi": projected,
                "phase": point["phase"],
                "safety": point["safety"],
                "status": status,
                "color": color,
                "is_optimal_window": point["hour"] in [13, 14, 15],
            }
        )
    return forecast
