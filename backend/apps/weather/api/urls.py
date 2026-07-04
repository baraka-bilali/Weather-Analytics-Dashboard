from django.urls import path

from apps.weather.api.views import (
    TaskStatusView,
    WeatherHistoryView,
    WeatherReportDetailView,
    WeatherReportsListView,
    WeatherSearchView,
)

app_name = "weather"

urlpatterns = [
    path("weather/search/", WeatherSearchView.as_view(), name="search"),
    path("weather/report/<int:report_id>/", WeatherReportDetailView.as_view(), name="report-detail"),
    path("weather/history/", WeatherHistoryView.as_view(), name="history"),
    path("weather/reports/", WeatherReportsListView.as_view(), name="reports-list"),
    path("tasks/status/<int:report_id>/", TaskStatusView.as_view(), name="task-status"),
]
