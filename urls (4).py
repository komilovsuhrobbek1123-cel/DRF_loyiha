"""Loyihaning asosiy manzillari."""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from . import pages

urlpatterns = [
    # HTML sahifalar
    path("", pages.ssr_page, name="home"),
    path("csr/", pages.csr_page, name="csr"),
    path("healthz/", pages.healthz, name="healthz"),
    path("admin/", admin.site.urls),
    # API
    path("api/auth/", include("users.urls")),
    path("api/", include("clinic.urls")),
    path("api-auth/", include("rest_framework.urls")),  # session orqali kirish
    # Hujjatlar
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Ochiq rasmlar. Katta loyihada buni Nginx yoki S3 bajaradi
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
