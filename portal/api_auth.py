from django.contrib.auth.models import AnonymousUser
from rest_framework import authentication, exceptions, permissions

from .models import Sensor


class SensorKeyAuthentication(authentication.BaseAuthentication):
    """Authenticates a physical sensor via the X-Api-Key header.

    Sets request.auth to the Sensor instance (there's no User to
    authenticate as, so request.user stays anonymous).
    """

    def authenticate(self, request):
        key = request.META.get("HTTP_X_API_KEY")
        if not key:
            return None

        try:
            sensor = Sensor.objects.select_related("station").get(api_key=key)
        except Sensor.DoesNotExist:
            raise exceptions.AuthenticationFailed("Invalid sensor API key.")

        if not sensor.is_active:
            raise exceptions.AuthenticationFailed("This sensor is inactive.")

        return (AnonymousUser(), sensor)

    def authenticate_header(self, request):
        return "Api-Key"


class HasSensorKey(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request, "auth", None) is not None
