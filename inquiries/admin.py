from django.contrib import admin, messages
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline

from .models import Inquiry, InquiryEvent
from notifications.models import OutboxMessage


class InquiryEventInline(TabularInline):
    model = InquiryEvent
    extra = 0
    can_delete = False
    tab = True
    readonly_fields = ("actor", "from_status", "to_status", "created_at")
    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


class InquiryOutboxInline(TabularInline):
    model = OutboxMessage
    extra = 0
    can_delete = False
    tab = True
    readonly_fields = (
        "purpose",
        "recipient",
        "subject",
        "status",
        "attempts",
        "available_at",
        "sent_at",
        "last_error",
    )
    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Inquiry)
class InquiryAdmin(ModelAdmin):
    list_display = ("reference", "full_name", "kind", "status", "email", "assigned_to", "created_at")
    list_filter = ("status", "kind", "created_at")
    search_fields = ("reference", "full_name", "email", "phone", "organization", "message")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_select_related = ("assigned_to",)
    readonly_fields = (
        "reference",
        "selection_snapshot",
        "consent_version",
        "created_at",
        "updated_at",
    )
    fieldsets = (
        (_("Submission"), {"fields": ("reference", "kind", "full_name", "email", "phone", "organization", "message")}),
        (_("Trip details"), {"fields": ("selected_interest", "selection_snapshot", "destination", "origin", "start_date", "end_date", "adults", "children", "rooms", "budget")}),
        (_("Workflow"), {"fields": ("status", "assigned_to", "internal_notes")}),
        (_("Consent and timestamps"), {"fields": ("privacy_consent", "consent_version", "created_at", "updated_at")}),
    )
    inlines = (InquiryEventInline, InquiryOutboxInline)

    def save_model(self, request, obj, form, change):
        old_status = None
        if change:
            old_status = Inquiry.objects.only("status").get(pk=obj.pk).status
        super().save_model(request, obj, form, change)
        if change and old_status != obj.status:
            InquiryEvent.objects.create(
                inquiry=obj,
                actor=request.user,
                from_status=old_status or "",
                to_status=obj.status,
            )
            self.message_user(request, _("Status history recorded."), messages.SUCCESS)


@admin.register(InquiryEvent)
class InquiryEventAdmin(ModelAdmin):
    list_display = ("inquiry", "from_status", "to_status", "actor", "created_at")
    list_filter = ("to_status", "created_at")
    search_fields = ("inquiry__full_name", "inquiry__email", "inquiry__reference")
    readonly_fields = ("inquiry", "actor", "from_status", "to_status", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
