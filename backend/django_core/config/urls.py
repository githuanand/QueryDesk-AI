"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.db import connection, DatabaseError
from django.http import JsonResponse
from django.urls import path, include


def home(request):
    return JsonResponse({
        "service": "QueryDesk AI Backend",
        "status": "running",
        "message": "Welcome to QueryDesk AI API.",
        "version": "1.0.0",
        "documentation": {
            "django_admin": "/admin/",
            "accounts_api": "/api/accounts/",
            "tickets_api": "/api/tickets/",
            "health_check": "/health/",
            "ai_service": "https://querydesk-ai-service.onrender.com/docs"
        }
    })


def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        return JsonResponse({
            "status": "healthy",
            "database": "connected",
            "service": "QueryDesk AI Backend"
        })

    except DatabaseError:
        return JsonResponse({
            "status": "unhealthy",
            "database": "disconnected",
            "service": "QueryDesk AI Backend"
        }, status=503)


urlpatterns = [
    path("", home, name="home"),
    path("health/", health_check, name="health-check"),

    path("admin/", admin.site.urls),

    path("api/accounts/", include("accounts.urls")),
    path("api/tickets/", include("tickets.urls")),
]