from rest_framework.permissions import AllowAny


class PublicReadPermission(AllowAny):
    """All weather endpoints are public for this academic demo."""

    pass
