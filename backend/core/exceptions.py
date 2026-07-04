import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from utils.exceptions import WeatherAnalyticsError

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """Centralized DRF exception handler."""
    if isinstance(exc, WeatherAnalyticsError):
        logger.warning("Business error: %s", exc.message)
        return Response(
            {
                "success": False,
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "detail": exc.detail,
                },
            },
            status=exc.status_code,
        )

    response = exception_handler(exc, context)
    if response is not None:
        response.data = {
            "success": False,
            "error": {
                "code": "api_error",
                "message": "Erreur lors du traitement de la requête.",
                "detail": response.data,
            },
        }
        return response

    logger.exception("Unhandled API exception")
    return Response(
        {
            "success": False,
            "error": {
                "code": "internal_server_error",
                "message": "Une erreur interne est survenue.",
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
