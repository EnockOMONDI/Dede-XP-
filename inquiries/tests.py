import uuid

from django.test import TestCase, override_settings

from .forms import InquiryForm
from .models import Inquiry, InquiryEvent, RateBucket, SubmissionKey
from .services import IdempotencyConflict, RateLimited, create_inquiry


def valid_payload(**overrides):
    payload = {
        "full_name": "  Amina  Otieno ",
        "email": "AMINA@example.com",
        "phone": "+254700000000",
        "organization": "",
        "kind": Inquiry.Kind.SAFARI,
        "selected_interest": "Kenya Family Safari",
        "destination": "Maasai Mara",
        "origin": "Nairobi",
        "start_date": "2027-01-10",
        "end_date": "2027-01-17",
        "adults": 2,
        "children": 1,
        "rooms": 1,
        "budget": "KES 300,000",
        "message": "Please help us plan this journey.",
        "privacy_consent": True,
        "selection_snapshot": {"selected_interest": "Kenya Family Safari", "destination": "Maasai Mara"},
    }
    payload.update(overrides)
    return payload


class InquiryFormTests(TestCase):
    def test_form_normalizes_and_validates_submission(self):
        form = InquiryForm({**valid_payload(), "submission_key": str(uuid.uuid4())})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["full_name"], "Amina Otieno")
        self.assertEqual(form.cleaned_data["email"], "amina@example.com")

    def test_organization_required_for_corporate_enquiry(self):
        form = InquiryForm({**valid_payload(kind=Inquiry.Kind.CORPORATE), "submission_key": str(uuid.uuid4())})
        self.assertFalse(form.is_valid())
        self.assertIn("organization", form.errors)


class InquiryServiceTests(TestCase):
    def test_creation_is_atomic_and_records_initial_event(self):
        form = InquiryForm({**valid_payload(), "submission_key": str(uuid.uuid4())})
        self.assertTrue(form.is_valid(), form.errors)
        inquiry, created = create_inquiry(data=form.inquiry_data(), submission_key=form.cleaned_data["submission_key"], ip_address="127.0.0.1")
        self.assertTrue(created)
        self.assertEqual(Inquiry.objects.count(), 1)
        self.assertEqual(InquiryEvent.objects.filter(inquiry=inquiry, to_status=Inquiry.Status.NEW).count(), 1)
        self.assertEqual(SubmissionKey.objects.get(inquiry=inquiry).fingerprint.__len__(), 64)

    def test_matching_idempotency_retry_returns_same_inquiry(self):
        form = InquiryForm({**valid_payload(), "submission_key": str(uuid.uuid4())})
        self.assertTrue(form.is_valid(), form.errors)
        key = form.cleaned_data["submission_key"]
        first, created_first = create_inquiry(data=form.inquiry_data(), submission_key=key, ip_address="127.0.0.2")
        second, created_second = create_inquiry(data=form.inquiry_data(), submission_key=key, ip_address="127.0.0.2")
        self.assertTrue(created_first)
        self.assertFalse(created_second)
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(Inquiry.objects.count(), 1)

    def test_different_payload_reusing_key_is_rejected(self):
        form = InquiryForm({**valid_payload(), "submission_key": str(uuid.uuid4())})
        self.assertTrue(form.is_valid(), form.errors)
        key = form.cleaned_data["submission_key"]
        create_inquiry(data=form.inquiry_data(), submission_key=key, ip_address="127.0.0.3")
        changed = {**form.inquiry_data(), "message": "A different request."}
        with self.assertRaises(IdempotencyConflict):
            create_inquiry(data=changed, submission_key=key, ip_address="127.0.0.3")

    @override_settings(ENQUIRY_EMAIL_LIMIT=1)
    def test_email_rate_limit_is_enforced(self):
        first_form = InquiryForm({**valid_payload(), "submission_key": str(uuid.uuid4())})
        self.assertTrue(first_form.is_valid(), first_form.errors)
        create_inquiry(data=first_form.inquiry_data(), submission_key=first_form.cleaned_data["submission_key"], ip_address="127.0.0.4")
        second_form = InquiryForm({**valid_payload(message="Second request."), "submission_key": str(uuid.uuid4())})
        self.assertTrue(second_form.is_valid(), second_form.errors)
        with self.assertRaises(RateLimited):
            create_inquiry(data=second_form.inquiry_data(), submission_key=second_form.cleaned_data["submission_key"], ip_address="127.0.0.5")
        self.assertGreaterEqual(RateBucket.objects.count(), 1)
