import logging
import time

from django.http import JsonResponse

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    """Log incoming HTTP requests with duration."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        duration_ms = (time.monotonic() - start) * 1000
        logger.info(
            "%s %s -> %s (%.1fms)",
            request.method,
            request.path,
            response.status_code,
            duration_ms,
        )
        return response


class ExceptionHandlingMiddleware:
    """Catch unhandled exceptions and return structured JSON."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        logger.exception("Unhandled exception on %s %s", request.method, request.path)
        return JsonResponse(
            {
                "success": False,
                "error": {
                    "code": "internal_server_error",
                    "message": "Une erreur interne est survenue.",
                    "detail": str(exception) if __debug__ else None,
                },
            },
            status=500,
        )
