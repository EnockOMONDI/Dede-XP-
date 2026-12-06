from django.contrib import admin
from django.urls import include
from django.urls import path

from .views import health, process_email_outbox, ready

urlpatterns = [
    path("", include("website.urls")),
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("ready/", ready, name="ready"),
    path("internal/email-worker/process", process_email_outbox, name="process_email_outbox"),
]
