"""Shared OpenAPI response helpers (drf-spectacular) so per-view annotations
stay one-liners. Message/detail bodies are what the auth views actually return;
DRF serializer validation errors are field-keyed maps and are described in
prose instead."""

from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers

MESSAGE_SCHEMA = inline_serializer(
    name="MessageResponse",
    fields={"message": serializers.CharField()},
)

ERROR_SCHEMA = inline_serializer(
    name="ErrorDetail",
    fields={"detail": serializers.CharField()},
)


def message_response(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=MESSAGE_SCHEMA, description=description)


def error_response(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=ERROR_SCHEMA, description=description)
