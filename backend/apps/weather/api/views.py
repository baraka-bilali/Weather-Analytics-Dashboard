import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.weather.models import City, SearchHistory, TaskExecution, WeatherReport
from apps.weather.serializers import (
    SearchHistorySerializer,
    SearchRequestSerializer,
    TaskStatusSerializer,
    WeatherReportListSerializer,
    WeatherReportSerializer,
)
from apps.weather.services import get_weather_service
from apps.weather.tasks.orchestrator import dispatch_weather_pipeline
from utils.exceptions import ReportNotFoundError, TaskNotFoundError

logger = logging.getLogger(__name__)


class WeatherSearchView(APIView):
    """
    POST /api/weather/search/

    Lance le pipeline Celery (group + chord) sans traitement synchrone.
    """

    def post(self, request):
        serializer = SearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        city_name = serializer.validated_data["city"]

        service = get_weather_service()
        coords = service.geocode_city(city_name)

        city, _ = City.objects.get_or_create(
            name=coords.city_name,
            country=coords.country,
            defaults={"latitude": coords.latitude, "longitude": coords.longitude},
        )
        if city.latitude is None:
            city.latitude = coords.latitude
            city.longitude = coords.longitude
            city.save(update_fields=["latitude", "longitude"])

        report = WeatherReport.objects.create(city=city, status=WeatherReport.Status.PENDING)

        SearchHistory.objects.create(
            city_name=city_name,
            report=report,
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
        )

        group_id = dispatch_weather_pipeline(report.id)

        logger.info("Search initiated for '%s' — report #%s, chord %s", city_name, report.id, group_id)

        return Response(
            {
                "success": True,
                "message": "Analyse météo lancée. Les tâches Celery s'exécutent en parallèle.",
                "data": {
                    "report_id": report.id,
                    "city": coords.city_name,
                    "country": coords.country,
                    "celery_group_id": group_id,
                    "status": report.status,
                    "poll_url": f"/api/weather/report/{report.id}/",
                    "tasks_url": f"/api/tasks/status/{report.id}/",
                },
            },
            status=status.HTTP_202_ACCEPTED,
        )

    @staticmethod
    def _get_client_ip(request):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")


class WeatherReportDetailView(APIView):
    """GET /api/weather/report/{id}/"""

    def get(self, request, report_id):
        try:
            report = WeatherReport.objects.select_related("city", "air_quality").prefetch_related(
                "forecasts", "task_executions"
            ).get(pk=report_id)
        except WeatherReport.DoesNotExist as exc:
            raise ReportNotFoundError(report_id) from exc

        serializer = WeatherReportSerializer(report)
        return Response({"success": True, "data": serializer.data})


class WeatherHistoryView(APIView):
    """GET /api/weather/history/"""

    def get(self, request):
        history = SearchHistory.objects.select_related("report", "report__city").all()[:50]
        serializer = SearchHistorySerializer(history, many=True)
        return Response({"success": True, "data": serializer.data})


class TaskStatusView(APIView):
    """GET /api/tasks/status/{report_id}/ — polling endpoint for task progress."""

    def get(self, request, report_id):
        try:
            report = WeatherReport.objects.get(pk=report_id)
        except WeatherReport.DoesNotExist as exc:
            raise ReportNotFoundError(report_id) from exc

        tasks = TaskExecution.objects.filter(report=report).order_by("task_type")
        serializer = TaskStatusSerializer(tasks, many=True)

        total = tasks.count()
        completed = tasks.filter(status=TaskExecution.Status.COMPLETED).count()
        running = tasks.filter(status=TaskExecution.Status.RUNNING).count()
        failed = tasks.filter(status=TaskExecution.Status.FAILED).count()

        return Response(
            {
                "success": True,
                "data": {
                    "report_id": report.id,
                    "report_status": report.status,
                    "celery_group_id": report.celery_group_id,
                    "progress": {
                        "total": total,
                        "completed": completed,
                        "running": running,
                        "failed": failed,
                        "pending": total - completed - running - failed,
                        "percentage": round((completed / total) * 100, 1) if total else 0,
                        "is_complete": report.status == WeatherReport.Status.COMPLETED,
                    },
                    "tasks": serializer.data,
                },
            }
        )


class WeatherReportsListView(APIView):
    """GET /api/weather/reports/ — list recent reports."""

    def get(self, request):
        reports = WeatherReport.objects.select_related("city").all()[:20]
        serializer = WeatherReportListSerializer(reports, many=True)
        return Response({"success": True, "data": serializer.data})
