from rest_framework import status


class WeatherAnalyticsError(Exception):
    """Base application exception."""

    def __init__(
        self,
        message: str,
        code: str = "error",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: dict | None = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.detail = detail or {}
        super().__init__(message)


class CityNotFoundError(WeatherAnalyticsError):
    def __init__(self, city_name: str):
        super().__init__(
            message=f"Ville introuvable : {city_name}",
            code="city_not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class WeatherAPIError(WeatherAnalyticsError):
    def __init__(self, message: str, detail: dict | None = None):
        super().__init__(
            message=message,
            code="weather_api_error",
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
        )


class ReportNotFoundError(WeatherAnalyticsError):
    def __init__(self, report_id: int):
        super().__init__(
            message=f"Rapport météo #{report_id} introuvable.",
            code="report_not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class TaskNotFoundError(WeatherAnalyticsError):
    def __init__(self, task_id: str):
        super().__init__(
            message=f"Tâche #{task_id} introuvable.",
            code="task_not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
