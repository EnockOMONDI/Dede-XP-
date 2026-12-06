from django.contrib import admin, messages
from django.utils import timezone
from unfold.admin import ModelAdmin

from .models import OutboxMessage, WorkerHeartbeat


@admin.action(description="Requeue selected messages")
def requeue_messages(modeladmin, request, queryset):
    updated = queryset.update(
        status=OutboxMessage.Status.PENDING,
        available_at=timezone.now(),
        lease_token=None,
        lease_until=None,
        sent_at=None,
        last_error="",
    )
    modeladmin.message_user(request, f"{updated} message(s) requeued.", messages.SUCCESS)


@admin.register(OutboxMessage)
class OutboxMessageAdmin(ModelAdmin):
    list_display = ("purpose", "recipient", "status", "attempts", "available_at", "sent_at", "updated_at")
    list_filter = ("status", "purpose", "created_at")
    search_fields = ("recipient", "subject", "inquiry__full_name", "inquiry__reference")
    date_hierarchy = "created_at"
    list_select_related = ("inquiry",)
    actions = (requeue_messages,)
    readonly_fields = (
        "inquiry",
        "purpose",
        "recipient",
        "subject",
        "html_body",
        "text_body",
        "reply_to",
        "status",
        "attempts",
        "available_at",
        "lease_token",
        "lease_until",
        "provider_message_id",
        "last_error",
        "sent_at",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(WorkerHeartbeat)
class WorkerHeartbeatAdmin(ModelAdmin):
    list_display = ("name", "last_seen_at", "processed_count", "last_error")
    readonly_fields = ("name", "last_seen_at", "processed_count", "last_error")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
