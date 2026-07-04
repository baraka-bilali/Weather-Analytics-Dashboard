"""Calculate a meteorological comfort index (0-100)."""


def calculate_comfort_index(
    temperature: float,
    humidity: int,
    wind_speed: float,
    uv_index: float,
    aqi: int,
) -> tuple[float, str]:
    """
    Composite comfort score based on temperature, humidity, wind, UV and air quality.
    Returns (score, label).
    """
    temp_score = _temperature_score(temperature)
    humidity_score = _humidity_score(humidity)
    wind_score = min(wind_speed * 10, 100) if 5 <= wind_speed <= 25 else max(0, 50 - abs(wind_speed - 10) * 5)
    uv_score = max(0, 100 - uv_index * 10)
    aqi_score = max(0, 100 - (aqi - 1) * 20)

    score = round(
        temp_score * 0.30
        + humidity_score * 0.20
        + wind_score * 0.15
        + uv_score * 0.15
        + aqi_score * 0.20,
        1,
    )

    if score >= 80:
        label = "Excellent"
    elif score >= 65:
        label = "Bon"
    elif score >= 50:
        label = "Correct"
    elif score >= 35:
        label = "Peu confortable"
    else:
        label = "Inconfortable"

    return score, label


def _temperature_score(temp: float) -> float:
    optimal = 22
    deviation = abs(temp - optimal)
    return max(0, 100 - deviation * 5)


def _humidity_score(humidity: int) -> float:
    if 40 <= humidity <= 60:
        return 100
    deviation = min(abs(humidity - 40), abs(humidity - 60))
    return max(0, 100 - deviation * 2)
