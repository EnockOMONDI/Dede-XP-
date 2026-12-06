from unittest.mock import patch

from django.core import mail
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from inquiries.models import Inquiry
from inquiries.services import create_inquiry
from .models import OutboxMessage, WorkerHeartbeat
from .services import process_batch


def enquiry_data(email="customer@example.com"):
    return {
        "kind": Inquiry.Kind.SAFARI,
        "full_name": "Amina Otieno",
        "email": email,
        "phone": "+254700000000",
        "organization": "",
        "message": "Please plan a Kenya safari.",
        "selected_interest": "Kenya Family Safari",
        "selection_snapshot": {"selected_interest": "Kenya Family Safari"},
        "destination": "Maasai Mara",
        "origin": "Nairobi",
        "adults": 2,
        "children": 0,
        "rooms": 1,
        "privacy_consent": True,
    }


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="Dede Test <noreply@example.com>",
    ENQUIRY_TEAM_EMAIL="team@example.com",
)
class OutboxTests(TestCase):
    def test_inquiry_queues_two_messages_and_batch_sends_them(self):
        inquiry, created = create_inquiry(data=enquiry_data(), submission_key="11111111-1111-1111-1111-111111111111", ip_address="127.0.0.1")
        self.assertTrue(created)
        self.assertEqual(OutboxMessage.objects.filter(inquiry=inquiry).count(), 2)

        result = process_batch()

        self.assertEqual(result, {"processed": 2, "sent": 2, "failed": 0})
        self.assertEqual(OutboxMessage.objects.filter(status=OutboxMessage.Status.SENT).count(), 2)
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(WorkerHeartbeat.objects.get(name="cloudflare-email-worker").processed_count, 2)

    @patch("notifications.services.EmailMultiAlternatives.send", side_effect=RuntimeError("provider down"))
    def test_failed_delivery_is_retried_and_recorded(self, send):
        create_inquiry(data=enquiry_data("failure@example.com"), submission_key="22222222-2222-2222-2222-222222222222", ip_address="127.0.0.2")

        result = process_batch(limit=1)

        self.assertEqual(result["failed"], 1)
        message = OutboxMessage.objects.order_by("pk").first()
        self.assertEqual(message.status, OutboxMessage.Status.PENDING)
        self.assertEqual(message.attempts, 1)
        self.assertEqual(message.last_error, "RuntimeError")
        self.assertGreater(message.available_at, timezone.now())


class WorkerEndpointTests(TestCase):
    @override_settings(
        CLOUDFLARE_EMAIL_WORKER_URL="https://worker.example/run",
        CLOUDFLARE_WORKER_TOKEN="django-to-worker-token",
    )
    @patch("notifications.services.requests.post")
    def test_enquiry_triggers_cloudflare_after_commit(self, post):
        post.return_value.raise_for_status.return_value = None
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            create_inquiry(
                data=enquiry_data("immediate@example.com"),
                submission_key="33333333-3333-3333-3333-333333333333",
                ip_address="127.0.0.3",
            )
        self.assertEqual(len(callbacks), 1)
        post.assert_called_once_with(
            "https://worker.example/run",
            headers={"X-Worker-Token": "django-to-worker-token", "Accept": "application/json"},
            timeout=(2, 5),
        )

    @override_settings(INTERNAL_WORKER_TOKEN="test-worker-token")
    def test_worker_endpoint_rejects_missing_token_and_accepts_valid_token(self):
        client = Client()
        url = reverse("process_email_outbox")
        self.assertEqual(client.post(url, HTTP_HOST="localhost").status_code, 404)
        response = client.post(url, HTTP_HOST="localhost", HTTP_X_WORKER_TOKEN="test-worker-token")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["processed"], 0)
