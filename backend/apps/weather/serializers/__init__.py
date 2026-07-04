from rest_framework import serializers

from apps.weather.models import AirQuality, City, Forecast, SearchHistory, TaskExecution, WeatherReport


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ["id", "name", "country", "latitude", "longitude"]


class ForecastSerializer(serializers.ModelSerializer):
    class Meta:
        model = Forecast
        fields = [
            "date", "temp_min", "temp_max", "humidity",
            "description", "icon", "wind_speed",
        ]


class AirQualitySerializer(serializers.ModelSerializer):
    aqi_level_display = serializers.CharField(source="get_aqi_level_display", read_only=True)

    class Meta:
        model = AirQuality
        fields = [
            "aqi", "aqi_level", "aqi_level_display",
            "pm2_5", "pm10", "co", "no2", "o3", "so2",
        ]


class TaskExecutionSerializer(serializers.ModelSerializer):
    task_type_display = serializers.CharField(source="get_task_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = TaskExecution
        fields = [
            "id", "task_type", "task_type_display", "celery_task_id",
            "status", "status_display", "worker_name",
            "retry_count", "started_at", "completed_at", "error_message",
        ]


class WeatherReportSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)
    forecasts = ForecastSerializer(many=True, read_only=True)
    air_quality = AirQualitySerializer(read_only=True)
    task_executions = TaskExecutionSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    progress = serializers.SerializerMethodField()

    class Meta:
        model = WeatherReport
        fields = [
            "id", "city", "status", "status_display", "progress",
            "temperature", "feels_like", "humidity", "pressure",
            "description", "icon",
            "wind_speed", "wind_direction", "wind_gust",
            "uv_index", "comfort_index", "comfort_label", "summary",
            "forecasts", "air_quality", "task_executions",
            "error_message", "created_at", "completed_at",
        ]

    def get_progress(self, obj):
        tasks = obj.task_executions.all()
        total = tasks.count()
        completed = tasks.filter(status=TaskExecution.Status.COMPLETED).count()
        running = tasks.filter(status=TaskExecution.Status.RUNNING).count()
        return {
            "total": total,
            "completed": completed,
            "running": running,
            "percentage": round((completed / total) * 100, 1) if total else 0,
        }


class WeatherReportListSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source="city.name", read_only=True)
    country = serializers.CharField(source="city.country", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = WeatherReport
        fields = [
            "id", "city_name", "country", "status", "status_display",
            "temperature", "description", "comfort_index", "created_at",
        ]


class SearchRequestSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=255, min_length=2, trim_whitespace=True)

    def validate_city(self, value):
        return value.strip().title() if value.isupper() or value.islower() else value.strip()


class SearchHistorySerializer(serializers.ModelSerializer):
    report = WeatherReportListSerializer(read_only=True)

    class Meta:
        model = SearchHistory
        fields = ["id", "city_name", "report", "created_at"]


class TaskStatusSerializer(serializers.ModelSerializer):
    task_type_display = serializers.CharField(source="get_task_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    report_id = serializers.IntegerField(source="report.id", read_only=True)

    class Meta:
        model = TaskExecution
        fields = [
            "id", "report_id", "task_type", "task_type_display",
            "celery_task_id", "status", "status_display",
            "worker_name", "result", "error_message",
            "retry_count", "started_at", "completed_at",
        ]
