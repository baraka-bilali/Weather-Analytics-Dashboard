from django.apps import AppConfig


class WeatherConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.weather"
    verbose_name = "Weather Analytics"

    def ready(self):
        import apps.weather.signals  # noqa: F401
