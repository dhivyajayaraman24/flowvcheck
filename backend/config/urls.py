from __future__ import annotations

from django.urls import path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def health(_request):
    return Response({"status": "ok"})


@api_view(["GET"])
def ready(_request):
    return Response({"status": "ready"})


@api_view(["GET"])
def session(_request):
    return Response({"authenticated": False})


app_name = "config"

urlpatterns = [
    path("api/health", health, name="health"),
    path("api/ready", ready, name="ready"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/session", session, name="session"),
]

