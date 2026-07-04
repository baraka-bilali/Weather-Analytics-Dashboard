import logging
from dataclasses import asdict

import requests
from celery import shared_task
from django.utils import timezone

from apps.weather.models import AirQuality, Forecast, TaskExecution, WeatherReport
from apps.weather.services import get_weather_service
from apps.weather.services.comfort import calculate_comfort_index
from apps.weather.services.summary import generate_weather_summary

logger = logging.getLogger(__name__)


def _get_coords(report_id: int):
    report = WeatherReport.objects.select_related("city").get(pk=report_id)
    from apps.weather.services.base import Coordinates

    return Coordinates(
        latitude=report.city.latitude,
        longitude=report.city.longitude,
        city_name=report.city.name,
        country=report.city.country,
    )


def _update_task_status(task_id: str, status: str, result: dict | None = None, error: str = ""):
    update_fields = {"status": status}
    if result is not None:
        update_fields["result"] = result
    if error:
        update_fields["error_message"] = error
    if status == TaskExecution.Status.RUNNING:
        update_fields["started_at"] = timezone.now()
        update_fields["worker_name"] = _update_task_status.__module__
    if status in (TaskExecution.Status.COMPLETED, TaskExecution.Status.FAILED):
        update_fields["completed_at"] = timezone.now()

    TaskExecution.objects.filter(celery_task_id=task_id).update(**update_fields)


def _mark_running(self, report_id: int, task_type: str):
    TaskExecution.objects.filter(
        report_id=report_id,
        task_type=task_type,
    ).update(
        status=TaskExecution.Status.RUNNING,
        started_at=timezone.now(),
        worker_name=self.request.hostname or "worker",
        celery_task_id=self.request.id,
    )


@shared_task(
    bind=True,
    name="weather.tasks.fetch_current_weather",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def fetch_current_weather(self, report_id: int):
    """Task 1 — Récupérer la météo actuelle."""
    _mark_running(self, report_id, TaskExecution.TaskType.CURRENT_WEATHER)
    logger.info("[Worker %s] Task 1: current weather for report #%s", self.request.hostname, report_id)

    service = get_weather_service()
    coords = _get_coords(report_id)
    data = service.get_current_weather(coords)
    result = asdict(data)

    report = WeatherReport.objects.get(pk=report_id)
    report.temperature = data.temperature
    report.feels_like = data.feels_like
    report.humidity = data.humidity
    report.pressure = data.pressure
    report.description = data.description
    report.icon = data.icon
    report.save(update_fields=[
        "temperature", "feels_like", "humidity", "pressure", "description", "icon", "updated_at"
    ])

    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.CURRENT_WEATHER
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(
    bind=True,
    name="weather.tasks.fetch_forecast",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def fetch_forecast(self, report_id: int):
    """Task 2 — Récupérer les prévisions sur 5 jours."""
    _mark_running(self, report_id, TaskExecution.TaskType.FORECAST)
    logger.info("[Worker %s] Task 2: forecast for report #%s", self.request.hostname, report_id)

    service = get_weather_service()
    coords = _get_coords(report_id)
    days = service.get_forecast(coords)

    report = WeatherReport.objects.get(pk=report_id)
    Forecast.objects.filter(report=report).delete()
    for day in days:
        Forecast.objects.create(
            report=report,
            date=day.date,
            temp_min=day.temp_min,
            temp_max=day.temp_max,
            humidity=day.humidity,
            description=day.description,
            icon=day.icon,
            wind_speed=day.wind_speed,
        )

    result = [asdict(d) for d in days]
    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.FORECAST
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(
    bind=True,
    name="weather.tasks.fetch_air_quality",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def fetch_air_quality(self, report_id: int):
    """Task 3 — Récupérer la qualité de l'air."""
    _mark_running(self, report_id, TaskExecution.TaskType.AIR_QUALITY)
    logger.info("[Worker %s] Task 3: air quality for report #%s", self.request.hostname, report_id)

    service = get_weather_service()
    coords = _get_coords(report_id)
    data = service.get_air_quality(coords)
    result = asdict(data)

    report = WeatherReport.objects.get(pk=report_id)
    AirQuality.objects.update_or_create(
        report=report,
        defaults={
            "aqi": data.aqi,
            "aqi_level": data.aqi_level,
            "pm2_5": data.pm2_5,
            "pm10": data.pm10,
            "co": data.co,
            "no2": data.no2,
            "o3": data.o3,
            "so2": data.so2,
        },
    )

    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.AIR_QUALITY
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(
    bind=True,
    name="weather.tasks.fetch_wind_info",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def fetch_wind_info(self, report_id: int):
    """Task 4 — Récupérer les informations sur le vent."""
    _mark_running(self, report_id, TaskExecution.TaskType.WIND)
    logger.info("[Worker %s] Task 4: wind for report #%s", self.request.hostname, report_id)

    service = get_weather_service()
    coords = _get_coords(report_id)
    data = service.get_wind_info(coords)
    result = asdict(data)

    report = WeatherReport.objects.get(pk=report_id)
    report.wind_speed = data.speed
    report.wind_direction = data.direction
    report.wind_gust = data.gust
    report.save(update_fields=["wind_speed", "wind_direction", "wind_gust", "updated_at"])

    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.WIND
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(
    bind=True,
    name="weather.tasks.fetch_uv_index",
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3,
)
def fetch_uv_index(self, report_id: int):
    """Task 5 — Récupérer l'indice UV."""
    _mark_running(self, report_id, TaskExecution.TaskType.UV_INDEX)
    logger.info("[Worker %s] Task 5: UV index for report #%s", self.request.hostname, report_id)

    service = get_weather_service()
    coords = _get_coords(report_id)
    data = service.get_uv_index(coords)
    result = asdict(data)

    report = WeatherReport.objects.get(pk=report_id)
    report.uv_index = data.uv_index
    report.save(update_fields=["uv_index", "updated_at"])

    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.UV_INDEX
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(bind=True, name="weather.tasks.calculate_comfort_index_task")
def calculate_comfort_index_task(self, parallel_results, report_id: int):
    """Task 6 — Calculer l'indice de confort (callback du chord)."""
    _mark_running(self, report_id, TaskExecution.TaskType.COMFORT_INDEX)
    logger.info("[Worker %s] Task 6: comfort index for report #%s", self.request.hostname, report_id)

    report = WeatherReport.objects.select_related("air_quality").prefetch_related("forecasts").get(pk=report_id)

    air_q = None
    if hasattr(report, "air_quality"):
        air_q = report.air_quality.aqi

    comfort_score, comfort_label = calculate_comfort_index(
        temperature=report.temperature or 20,
        humidity=report.humidity or 50,
        wind_speed=report.wind_speed or 0,
        uv_index=report.uv_index or 0,
        aqi=air_q or 2,
    )

    report.comfort_index = comfort_score
    report.comfort_label = comfort_label
    report.save(update_fields=["comfort_index", "comfort_label", "updated_at"])

    result = {"comfort_index": comfort_score, "comfort_label": comfort_label}
    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.COMFORT_INDEX
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    return result


@shared_task(bind=True, name="weather.tasks.generate_summary_task")
def generate_summary_task(self, comfort_result, report_id: int):
    """Task 7 — Générer le résumé en langage naturel."""
    _mark_running(self, report_id, TaskExecution.TaskType.SUMMARY)
    logger.info("[Worker %s] Task 7: summary for report #%s", self.request.hostname, report_id)

    report = WeatherReport.objects.select_related("city", "air_quality").prefetch_related("forecasts").get(
        pk=report_id
    )

    summary = generate_weather_summary(report)
    report.summary = summary
    report.status = WeatherReport.Status.COMPLETED
    report.completed_at = timezone.now()
    report.save(update_fields=["summary", "status", "completed_at", "updated_at"])

    result = {"summary": summary}
    TaskExecution.objects.filter(
        report_id=report_id, task_type=TaskExecution.TaskType.SUMMARY
    ).update(status=TaskExecution.Status.COMPLETED, result=result, completed_at=timezone.now())

    logger.info("Report #%s completed successfully", report_id)
    return result


@shared_task(bind=True, name="weather.tasks.handle_pipeline_error")
def handle_pipeline_error(self, request, exc, traceback, report_id: int):
    """Error callback when the chord pipeline fails."""
    logger.error("Pipeline failed for report #%s: %s", report_id, exc)
    WeatherReport.objects.filter(pk=report_id).update(
        status=WeatherReport.Status.FAILED,
        error_message=str(exc),
    )
    TaskExecution.objects.filter(report_id=report_id, status__in=[
        TaskExecution.Status.PENDING, TaskExecution.Status.RUNNING
    ]).update(status=TaskExecution.Status.FAILED, error_message=str(exc), completed_at=timezone.now())


@shared_task(name="weather.tasks.cleanup_old_reports")
def cleanup_old_reports():
    """Periodic task — purge reports older than 30 days."""
    from datetime import timedelta

    cutoff = timezone.now() - timedelta(days=30)
    deleted, _ = WeatherReport.objects.filter(created_at__lt=cutoff, status="completed").delete()
    logger.info("Cleaned up %s old weather reports", deleted)
    return deleted
