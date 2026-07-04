from django.contrib import admin

from apps.weather.models import AirQuality, City, Forecast, SearchHistory, TaskExecution, WeatherReport


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "latitude", "longitude", "created_at")
    search_fields = ("name", "country")


class ForecastInline(admin.TabularInline):
    model = Forecast
    extra = 0


class TaskExecutionInline(admin.TabularInline):
    model = TaskExecution
    extra = 0
    readonly_fields = ("celery_task_id", "status", "worker_name", "started_at", "completed_at")


@admin.register(WeatherReport)
class WeatherReportAdmin(admin.ModelAdmin):
    list_display = ("id", "city", "status", "temperature", "comfort_index", "created_at")
    list_filter = ("status",)
    inlines = [ForecastInline, TaskExecutionInline]
    search_fields = ("city__name",)


@admin.register(AirQuality)
class AirQualityAdmin(admin.ModelAdmin):
    list_display = ("report", "aqi", "aqi_level", "pm2_5", "pm10")


@admin.register(TaskExecution)
class TaskExecutionAdmin(admin.ModelAdmin):
    list_display = ("celery_task_id", "task_type", "status", "worker_name", "report", "created_at")
    list_filter = ("status", "task_type")
    search_fields = ("celery_task_id",)


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ("city_name", "report", "ip_address", "created_at")
    search_fields = ("city_name",)
