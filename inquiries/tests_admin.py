import uuid

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory
from django.test import TestCase, override_settings
from django.urls import reverse

from inquiries.models import Inquiry, InquiryEvent
from inquiries.services import create_inquiry
from notifications.models import OutboxMessage


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class AdminOperationsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="ops", email="ops@example.com", password="test-password-strong"
        )
        self.client.force_login(self.user)
        self.inquiry, _ = create_inquiry(
            data={
                "kind": Inquiry.Kind.SAFARI,
                "full_name": "Amina Otieno",
                "email": "amina@example.com",
                "message": "Plan a Kenya safari.",
                "privacy_consent": True,
            },
            submission_key=uuid.uuid4(),
            ip_address="127.0.0.1",
        )

    def test_unfold_admin_is_available_for_staff(self):
        response = self.client.get(reverse("admin:inquiries_inquiry_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dede Expeditions")

    def test_status_change_creates_audit_event(self):
        from inquiries.admin import InquiryAdmin

        request = RequestFactory().post("/admin/inquiries/inquiry/")
        request.user = self.user
        SessionMiddleware(lambda request: None).process_request(request)
        MessageMiddleware(lambda request: None).process_request(request)
        changed = Inquiry.objects.get(pk=self.inquiry.pk)
        changed.status = Inquiry.Status.CONTACTED
        InquiryAdmin(Inquiry, admin.site).save_model(request, changed, None, True)
        self.assertTrue(InquiryEvent.objects.filter(inquiry=self.inquiry, to_status=Inquiry.Status.CONTACTED, actor=self.user).exists())

    def test_outbox_requeue_action_makes_message_pending(self):
        message = OutboxMessage.objects.filter(inquiry=self.inquiry).first()
        message.status = OutboxMessage.Status.FAILED
        message.last_error = "RuntimeError"
        message.save(update_fields=["status", "last_error"])
        response = self.client.post(
            reverse("admin:notifications_outboxmessage_changelist"),
            {"action": "requeue_messages", "_selected_action": [str(message.pk)]},
        )
        self.assertEqual(response.status_code, 302)
        message.refresh_from_db()
        self.assertEqual(message.status, OutboxMessage.Status.PENDING)
        self.assertEqual(message.last_error, "")
