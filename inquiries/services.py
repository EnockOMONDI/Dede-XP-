import hashlib
import hmac
import json
import time
import uuid

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import F

from notifications.services import queue_inquiry_emails

from .models import Inquiry, InquiryEvent, NewsletterSubscription, RateBucket, ServiceRequest, SubmissionKey


class IdempotencyConflict(Exception):
    """The same submission key was reused with different validated data."""


class RateLimited(Exception):
    """The client or email has exceeded its configured hourly allowance."""


def _digest(value):
    return hmac.new(settings.SECRET_KEY.encode(), value.encode(), hashlib.sha256).hexdigest()


def check_limits(*, ip_address, email):
    """Increment shared hourly counters without storing raw IP addresses."""

    window = int(time.time() // 3600)
    limits = (("ip", ip_address, settings.ENQUIRY_IP_LIMIT), ("email", email.lower(), settings.ENQUIRY_EMAIL_LIMIT))
    for label, value, limit in limits:
        key = _digest(f"{label}:{value}")
        bucket, _ = RateBucket.objects.get_or_create(key=key, window=window)
        RateBucket.objects.filter(pk=bucket.pk).update(count=F("count") + 1)
        bucket.refresh_from_db(fields=["count"])
        if bucket.count > limit:
            raise RateLimited(label)


def _fingerprint(data):
    canonical = json.dumps(data, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def _json_safe(value):
    if hasattr(value, "pk"):
        return {"id": value.pk, "name": str(value)}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


@transaction.atomic
def create_inquiry(*, data, submission_key, ip_address):
    """Persist one enquiry atomically and make retries return the same record."""

    key = submission_key if isinstance(submission_key, uuid.UUID) else uuid.UUID(str(submission_key))
    fingerprint = _fingerprint(data)
    submission, created = SubmissionKey.objects.get_or_create(key=key, defaults={"fingerprint": fingerprint})
    submission = SubmissionKey.objects.select_for_update().get(pk=submission.pk)
    if not created and submission.fingerprint != fingerprint:
        raise IdempotencyConflict("Submission key was reused with different details.")
    if submission.inquiry_id:
        return submission.inquiry, False

    check_limits(ip_address=ip_address, email=data["email"])
    inquiry = Inquiry.objects.create(**data)
    InquiryEvent.objects.create(to_status=Inquiry.Status.NEW, inquiry=inquiry)
    queue_inquiry_emails(inquiry)
    transaction.on_commit(_trigger_email_worker)
    submission.inquiry = inquiry
    submission.save(update_fields=["inquiry"])
    return inquiry, True


def _trigger_email_worker():
    """Trigger Cloudflare only after the enquiry and outbox commit succeeds."""

    from notifications.services import trigger_cloudflare_worker

    trigger_cloudflare_worker()


@transaction.atomic
def create_service_request(*, form, ip_address):
    """Persist a typed request through the same enquiry and email pipeline."""

    inquiry, created = create_inquiry(
        data=form.inquiry_data(),
        submission_key=form.cleaned_data["submission_key"],
        ip_address=ip_address,
    )
    details = {key: _json_safe(value) for key, value in form.payload().items()}
    package = form.cleaned_data.get("package")
    destination = form.cleaned_data.get("destination")
    service_request, _ = ServiceRequest.objects.get_or_create(
        inquiry=inquiry,
        defaults={
            "service_type": form.service_type,
            "package": package if getattr(package, "pk", None) else None,
            "destination": destination if getattr(destination, "pk", None) else None,
            "details": details,
        },
    )
    return service_request, created


def subscribe_to_newsletter(*, email, ip_address):
    check_limits(ip_address=ip_address, email=email)
    return NewsletterSubscription.objects.get_or_create(email=email, defaults={"privacy_consent": True})
