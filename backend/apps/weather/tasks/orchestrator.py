"""Celery task orchestration using group + chord for parallel execution."""

import logging

from celery import chain, chord, group

from apps.weather.models import TaskExecution, WeatherReport
from apps.weather.tasks.weather_tasks import (
    calculate_comfort_index_task,
    fetch_air_quality,
    fetch_current_weather,
    fetch_forecast,
    fetch_uv_index,
    fetch_wind_info,
    generate_summary_task,
    handle_pipeline_error,
)

logger = logging.getLogger(__name__)

TASK_DEFINITIONS = [
    (TaskExecution.TaskType.CURRENT_WEATHER, fetch_current_weather),
    (TaskExecution.TaskType.FORECAST, fetch_forecast),
    (TaskExecution.TaskType.AIR_QUALITY, fetch_air_quality),
    (TaskExecution.TaskType.WIND, fetch_wind_info),
    (TaskExecution.TaskType.UV_INDEX, fetch_uv_index),
]

POST_PARALLEL_TASKS = [
    (TaskExecution.TaskType.COMFORT_INDEX, calculate_comfort_index_task),
    (TaskExecution.TaskType.SUMMARY, generate_summary_task),
]


def create_task_executions(report: WeatherReport) -> list[TaskExecution]:
    """Pre-create TaskExecution records for all pipeline steps."""
    executions = []
    all_types = [t[0] for t in TASK_DEFINITIONS] + [t[0] for t in POST_PARALLEL_TASKS]
    for task_type in all_types:
        executions.append(
            TaskExecution(
                report=report,
                task_type=task_type,
                celery_task_id=f"pending-{report.pk}-{task_type}",
                status=TaskExecution.Status.PENDING,
            )
        )
    return TaskExecution.objects.bulk_create(executions)


def dispatch_weather_pipeline(report_id: int) -> str:
    """
    Dispatch the weather analysis pipeline.

    Architecture Celery :
    1. group(tasks 1-5) — exécution parallèle sur les workers
    2. chord callback — task 6 (confort)
    3. chain — task 7 (résumé)

    Returns the chord/group id for tracking.
    """
    report = WeatherReport.objects.get(pk=report_id)
    report.status = WeatherReport.Status.PROCESSING
    report.save(update_fields=["status", "updated_at"])

    create_task_executions(report)

    error_sig = handle_pipeline_error.s(report_id)

    parallel_group = group(
        fetch_current_weather.s(report_id).set(link_error=error_sig),
        fetch_forecast.s(report_id).set(link_error=error_sig),
        fetch_air_quality.s(report_id).set(link_error=error_sig),
        fetch_wind_info.s(report_id).set(link_error=error_sig),
        fetch_uv_index.s(report_id).set(link_error=error_sig),
    )

    workflow = chord(
        parallel_group,
        chain(
            calculate_comfort_index_task.s(report_id).set(link_error=error_sig),
            generate_summary_task.s(report_id).set(link_error=error_sig),
        ),
    )
    pipeline = workflow.apply_async()

    group_id = pipeline.id
    report.celery_group_id = group_id
    report.save(update_fields=["celery_group_id"])

    logger.info(
        "Dispatched weather pipeline for report #%s — chord id: %s (5 parallel + 2 sequential)",
        report_id,
        group_id,
    )
    return group_id
