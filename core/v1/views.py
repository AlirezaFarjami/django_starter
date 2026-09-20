from datetime import datetime

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

# Create your views here.


@extend_schema(
    operation_id="health_check",
    summary="Health check",
    description="Liveness probe; no auth.",
    responses=inline_serializer(
        name="HealthCheck",
        fields={
            "status": serializers.CharField(),
            "timestamp": serializers.CharField(),
            "version": serializers.CharField(),
            "message": serializers.CharField(),
        },
    ),
)
@api_view(["GET"])
def health_check(request):
    """
    Basic health check endpoint for API v1.
    Returns status and current timestamp.
    """
    return Response(
        {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "v1",
            "message": "project API is running",
        }
    )
