"""URL routing for public health checks, schema, session, and invitation APIs."""

from __future__ import annotations

from django.urls import path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.decorators import api_view
from rest_framework.response import Response

from core.session_api import accept_invitation, session


@api_view(["GET"])
def health(_request):
    return Response({"status": "ok"})


@api_view(["GET"])
def ready(_request):
    return Response({"status": "ready"})


app_name = "config"

urlpatterns = [
    path("api/health", health, name="health"),
    path("api/ready", ready, name="ready"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/session", session, name="session"),
    path("api/v1/invitations/<uuid:invitation_id>/accept", accept_invitation, name="accept-invitation"),
]

