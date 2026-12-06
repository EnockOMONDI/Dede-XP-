from django.contrib import admin
from django.urls import include
from django.urls import path

from .views import health, ready

urlpatterns = [
    path("", include("website.urls")),
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("ready/", ready, name="ready"),
]
