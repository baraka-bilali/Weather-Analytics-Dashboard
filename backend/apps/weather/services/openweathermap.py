import logging

import requests
from django.conf import settings

from apps.weather.services.base import (
    AirQualityData,
    BaseWeatherService,
    Coordinates,
    CurrentWeatherData,
    ForecastDay,
    UVData,
    WindData,
)
from utils.exceptions import CityNotFoundError, WeatherAPIError

logger = logging.getLogger(__name__)

AQI_LABELS = {
    1: "good",
    2: "fair",
    3: "moderate",
    4: "poor",
    5: "very_poor",
}

WIND_DIRECTIONS = [
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO",
]


class OpenWeatherMapService(BaseWeatherService):
    BASE_URL = "https://api.openweathermap.org"
    GEO_URL = "https://api.openweathermap.org/geo/1.0/direct"

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.WEATHER_API_KEY
        self.session = requests.Session()
        self.session.params = {"appid": self.api_key, "units": "metric", "lang": "fr"}

    def _request(self, url: str, params: dict | None = None) -> dict | list:
        if not self.api_key:
            raise WeatherAPIError("Clé API météo non configurée (WEATHER_API_KEY).")

        try:
            response = self.session.get(url, params=params or {}, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                raise CityNotFoundError(params.get("q", "unknown") if params else "unknown") from exc
            logger.error("OpenWeatherMap HTTP error: %s", exc)
            raise WeatherAPIError(
                "Erreur lors de l'appel à l'API météo.",
                detail={"status_code": exc.response.status_code if exc.response else None},
            ) from exc
        except requests.exceptions.RequestException as exc:
            logger.error("OpenWeatherMap request failed: %s", exc)
            raise WeatherAPIError("Impossible de contacter l'API météo.") from exc

    def geocode_city(self, city_name: str) -> Coordinates:
        results = self._request(self.GEO_URL, {"q": city_name, "limit": 1})
        if not results:
            raise CityNotFoundError(city_name)

        location = results[0]
        return Coordinates(
            latitude=location["lat"],
            longitude=location["lon"],
            city_name=location.get("local_names", {}).get("fr", location.get("name", city_name)),
            country=location.get("country", ""),
        )

    def get_current_weather(self, coords: Coordinates) -> CurrentWeatherData:
        data = self._request(
            f"{self.BASE_URL}/data/2.5/weather",
            {"lat": coords.latitude, "lon": coords.longitude},
        )
        return CurrentWeatherData(
            temperature=data["main"]["temp"],
            feels_like=data["main"]["feels_like"],
            humidity=data["main"]["humidity"],
            pressure=data["main"]["pressure"],
            description=data["weather"][0]["description"].capitalize(),
            icon=data["weather"][0]["icon"],
            wind_speed=data.get("wind", {}).get("speed", 0),
            wind_direction=data.get("wind", {}).get("deg", 0),
        )

    def get_forecast(self, coords: Coordinates) -> list[ForecastDay]:
        data = self._request(
            f"{self.BASE_URL}/data/2.5/forecast",
            {"lat": coords.latitude, "lon": coords.longitude},
        )

        daily: dict[str, dict] = {}
        for item in data.get("list", []):
            date_str = item["dt_txt"][:10]
            if date_str not in daily:
                daily[date_str] = {
                    "temps": [],
                    "humidities": [],
                    "descriptions": [],
                    "icons": [],
                    "winds": [],
                }
            daily[date_str]["temps"].append(item["main"]["temp"])
            daily[date_str]["humidities"].append(item["main"]["humidity"])
            daily[date_str]["descriptions"].append(item["weather"][0]["description"])
            daily[date_str]["icons"].append(item["weather"][0]["icon"])
            daily[date_str]["winds"].append(item.get("wind", {}).get("speed", 0))

        forecast_days = []
        for date_str in sorted(daily.keys())[:5]:
            day = daily[date_str]
            forecast_days.append(
                ForecastDay(
                    date=date_str,
                    temp_min=min(day["temps"]),
                    temp_max=max(day["temps"]),
                    humidity=int(sum(day["humidities"]) / len(day["humidities"])),
                    description=day["descriptions"][len(day["descriptions"]) // 2].capitalize(),
                    icon=day["icons"][len(day["icons"]) // 2],
                    wind_speed=max(day["winds"]),
                )
            )
        return forecast_days

    def get_air_quality(self, coords: Coordinates) -> AirQualityData:
        data = self._request(
            f"{self.BASE_URL}/data/2.5/air_pollution",
            {"lat": coords.latitude, "lon": coords.longitude},
        )
        components = data["list"][0]["components"]
        aqi = data["list"][0]["main"]["aqi"]
        return AirQualityData(
            aqi=aqi,
            aqi_level=AQI_LABELS.get(aqi, "moderate"),
            pm2_5=components.get("pm2_5"),
            pm10=components.get("pm10"),
            co=components.get("co"),
            no2=components.get("no2"),
            o3=components.get("o3"),
            so2=components.get("so2"),
        )

    def get_wind_info(self, coords: Coordinates) -> WindData:
        data = self._request(
            f"{self.BASE_URL}/data/2.5/weather",
            {"lat": coords.latitude, "lon": coords.longitude},
        )
        wind = data.get("wind", {})
        direction = wind.get("deg", 0)
        index = int((direction + 11.25) / 22.5) % 16
        return WindData(
            speed=wind.get("speed", 0),
            direction=direction,
            gust=wind.get("gust"),
            direction_label=WIND_DIRECTIONS[index],
        )

    def get_uv_index(self, coords: Coordinates) -> UVData:
        try:
            data = self._request(
                f"{self.BASE_URL}/data/2.5/onecall",
                {
                    "lat": coords.latitude,
                    "lon": coords.longitude,
                    "exclude": "minutely,hourly,daily,alerts",
                },
            )
            uv = data.get("current", {}).get("uvi", 0)
        except WeatherAPIError:
            uv = self._fetch_uv_from_open_meteo(coords)
        return UVData(uv_index=uv, risk_level=self._uv_risk_label(uv))

    def _fetch_uv_from_open_meteo(self, coords: Coordinates) -> float:
        """Fallback gratuit via Open-Meteo (aucune clé API requise)."""
        try:
            response = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": coords.latitude,
                    "longitude": coords.longitude,
                    "current": "uv_index",
                },
                timeout=10,
            )
            response.raise_for_status()
            return float(response.json()["current"]["uv_index"])
        except (requests.RequestException, KeyError, ValueError) as exc:
            logger.warning("Open-Meteo UV fallback failed: %s", exc)
            return 3.0

    @staticmethod
    def _uv_risk_label(uv: float) -> str:
        if uv < 3:
            return "Faible"
        if uv < 6:
            return "Modéré"
        if uv < 8:
            return "Élevé"
        if uv < 11:
            return "Très élevé"
        return "Extrême"
