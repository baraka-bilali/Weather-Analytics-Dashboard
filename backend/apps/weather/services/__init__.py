from django.conf import settings

from apps.weather.services.base import BaseWeatherService
from apps.weather.services.openweathermap import OpenWeatherMapService


def get_weather_service() -> BaseWeatherService:
    """Factory — inject the configured weather provider."""
    provider = settings.WEATHER_API_PROVIDER.lower()
    if provider == "openweathermap":
        return OpenWeatherMapService()
    raise ValueError(f"Unknown weather provider: {provider}")
