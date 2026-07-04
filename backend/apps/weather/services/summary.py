"""Generate a natural language weather summary from report data."""

from apps.weather.models import WeatherReport

AQI_LABELS_FR = {
    "good": "bonne",
    "fair": "correcte",
    "moderate": "modérée",
    "poor": "mauvaise",
    "very_poor": "très mauvaise",
}


def generate_weather_summary(report: WeatherReport) -> str:
    city = report.city.name
    temp = report.temperature
    desc = report.description or "conditions variables"
    humidity = report.humidity
    wind = report.wind_speed
    uv = report.uv_index
    comfort = report.comfort_label or "N/A"
    comfort_score = report.comfort_index

    parts = [
        f"À {city}, la température actuelle est de {temp:.1f}°C avec {desc.lower()}.",
    ]

    if humidity is not None:
        parts.append(f"L'humidité est de {humidity}%.")

    if wind is not None:
        direction = _wind_direction_fr(report.wind_direction)
        parts.append(f"Le vent souffle à {wind:.1f} m/s{direction}.")

    if uv is not None:
        parts.append(f"L'indice UV est de {uv:.1f}.")

    if hasattr(report, "air_quality") and report.air_quality:
        aqi_label = AQI_LABELS_FR.get(report.air_quality.aqi_level, report.air_quality.aqi_level)
        parts.append(f"La qualité de l'air est {aqi_label} (AQI: {report.air_quality.aqi}/5).")

    forecasts = list(report.forecasts.all()[:3])
    if forecasts:
        forecast_text = ", ".join(
            f"{f.date}: {f.temp_min:.0f}°/{f.temp_max:.0f}°" for f in forecasts
        )
        parts.append(f"Prévisions proches : {forecast_text}.")

    parts.append(
        f"Indice de confort global : {comfort} ({comfort_score}/100)."
    )

    return " ".join(parts)


def _wind_direction_fr(degrees: int | None) -> str:
    if degrees is None:
        return ""
    directions = ["nord", "nord-est", "est", "sud-est", "sud", "sud-ouest", "ouest", "nord-ouest"]
    index = int((degrees + 22.5) / 45) % 8
    return f" du {directions[index]}"
