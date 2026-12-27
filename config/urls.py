from django.urls import path
from django.http import JsonResponse
from django.contrib import admin
from django.views.static import serve
from django.conf import settings
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)
from desk import api

dist = settings.BASE_DIR / "frontend" / "dist"
urlpatterns = [
    path("health/", lambda request: JsonResponse({"status": "ok"})),
    path("admin/", admin.site.urls),
    path("api/login/", TokenObtainPairView.as_view()),
    path("api/refresh/", TokenRefreshView.as_view()),
    path("api/logout/", TokenBlacklistView.as_view()),
    path("api/register/", api.register),
    path("api/workspace/", api.workspace),
    path("api/tickets/", api.collection),
    path("api/tickets/<int:pk>/", api.detail),
    path("api/tickets/<int:pk>/messages/", api.message),
    path("api/tickets/<int:pk>/draft/", api.suggest),
    path("api/preview/", api.preview),
]

if not settings.HOSTED:
    urlpatterns += [
        path("", serve, {"path": "index.html", "document_root": dist}),
        path("assets/<str:path>", serve, {"document_root": dist / "assets"}),
    ]
