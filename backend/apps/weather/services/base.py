from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Coordinates:
    latitude: float
    longitude: float
    city_name: str
    country: str = ""


@dataclass
class CurrentWeatherData:
    temperature: float
    feels_like: float
    humidity: int
    pressure: int
    description: str
    icon: str
    wind_speed: float = 0.0
    wind_direction: int = 0


@dataclass
class ForecastDay:
    date: str
    temp_min: float
    temp_max: float
    humidity: int
    description: str
    icon: str
    wind_speed: float = 0.0


@dataclass
class AirQualityData:
    aqi: int
    aqi_level: str
    pm2_5: float | None = None
    pm10: float | None = None
    co: float | None = None
    no2: float | None = None
    o3: float | None = None
    so2: float | None = None


@dataclass
class WindData:
    speed: float
    direction: int
    gust: float | None = None
    direction_label: str = ""


@dataclass
class UVData:
    uv_index: float
    risk_level: str = ""


@dataclass
class WeatherServiceResponse:
    coordinates: Coordinates
    current: CurrentWeatherData | None = None
    forecast: list[ForecastDay] = field(default_factory=list)
    air_quality: AirQualityData | None = None
    wind: WindData | None = None
    uv: UVData | None = None


class BaseWeatherService(ABC):
    """Abstract weather service — swap providers without changing tasks."""

    @abstractmethod
    def geocode_city(self, city_name: str) -> Coordinates:
        pass

    @abstractmethod
    def get_current_weather(self, coords: Coordinates) -> CurrentWeatherData:
        pass

    @abstractmethod
    def get_forecast(self, coords: Coordinates) -> list[ForecastDay]:
        pass

    @abstractmethod
    def get_air_quality(self, coords: Coordinates) -> AirQualityData:
        pass

    @abstractmethod
    def get_wind_info(self, coords: Coordinates) -> WindData:
        pass

    @abstractmethod
    def get_uv_index(self, coords: Coordinates) -> UVData:
        pass
