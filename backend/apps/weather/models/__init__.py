from django.db import models


class City(models.Model):
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=100, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Cities"
        ordering = ["name"]
        unique_together = ["name", "country"]

    def __str__(self):
        return f"{self.name}, {self.country}" if self.country else self.name


class WeatherReport(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        PROCESSING = "processing", "En cours"
        COMPLETED = "completed", "Terminé"
        FAILED = "failed", "Échoué"

    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="reports")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    celery_group_id = models.CharField(max_length=255, blank=True)

    temperature = models.FloatField(null=True, blank=True)
    feels_like = models.FloatField(null=True, blank=True)
    humidity = models.IntegerField(null=True, blank=True)
    pressure = models.IntegerField(null=True, blank=True)
    description = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=20, blank=True)

    wind_speed = models.FloatField(null=True, blank=True)
    wind_direction = models.IntegerField(null=True, blank=True)
    wind_gust = models.FloatField(null=True, blank=True)

    uv_index = models.FloatField(null=True, blank=True)
    comfort_index = models.FloatField(null=True, blank=True)
    comfort_label = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)

    raw_data = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Report #{self.pk} - {self.city.name} ({self.status})"


class Forecast(models.Model):
    report = models.ForeignKey(WeatherReport, on_delete=models.CASCADE, related_name="forecasts")
    date = models.DateField()
    temp_min = models.FloatField()
    temp_max = models.FloatField()
    humidity = models.IntegerField(null=True, blank=True)
    description = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=20, blank=True)
    wind_speed = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["date"]
        unique_together = ["report", "date"]

    def __str__(self):
        return f"{self.date} - {self.temp_min}°/{self.temp_max}°"


class AirQuality(models.Model):
    class AQILevel(models.TextChoices):
        GOOD = "good", "Bon"
        FAIR = "fair", "Correct"
        MODERATE = "moderate", "Modéré"
        POOR = "poor", "Mauvais"
        VERY_POOR = "very_poor", "Très mauvais"

    report = models.OneToOneField(WeatherReport, on_delete=models.CASCADE, related_name="air_quality")
    aqi = models.IntegerField()
    aqi_level = models.CharField(max_length=20, choices=AQILevel.choices)
    pm2_5 = models.FloatField(null=True, blank=True)
    pm10 = models.FloatField(null=True, blank=True)
    co = models.FloatField(null=True, blank=True)
    no2 = models.FloatField(null=True, blank=True)
    o3 = models.FloatField(null=True, blank=True)
    so2 = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"AQI {self.aqi} ({self.aqi_level})"


class TaskExecution(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        RUNNING = "running", "En cours"
        COMPLETED = "completed", "Terminée"
        FAILED = "failed", "Échouée"
        RETRY = "retry", "Nouvelle tentative"

    class TaskType(models.TextChoices):
        CURRENT_WEATHER = "current_weather", "Météo actuelle"
        FORECAST = "forecast", "Prévisions 5 jours"
        AIR_QUALITY = "air_quality", "Qualité de l'air"
        WIND = "wind", "Informations vent"
        UV_INDEX = "uv_index", "Indice UV"
        COMFORT_INDEX = "comfort_index", "Indice de confort"
        SUMMARY = "summary", "Résumé naturel"

    report = models.ForeignKey(WeatherReport, on_delete=models.CASCADE, related_name="task_executions")
    task_type = models.CharField(max_length=30, choices=TaskType.choices)
    celery_task_id = models.CharField(max_length=255, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    worker_name = models.CharField(max_length=255, blank=True)
    result = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["task_type"]

    def __str__(self):
        return f"{self.get_task_type_display()} - {self.status}"


class SearchHistory(models.Model):
    city_name = models.CharField(max_length=255)
    report = models.ForeignKey(
        WeatherReport, on_delete=models.SET_NULL, null=True, blank=True, related_name="searches"
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Search histories"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.city_name} @ {self.created_at}"
