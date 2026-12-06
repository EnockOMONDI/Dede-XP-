import logging
import uuid
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.db.models import F, Q
from django.template.loader import render_to_string
from django.utils import timezone
import requests

from .models import OutboxMessage, WorkerHeartbeat

logger = logging.getLogger(__name__)


def queue_inquiry_emails(inquiry):
    """Create both notification messages inside the enquiry transaction."""

    context = {"inquiry": inquiry}
    team_email = settings.ENQUIRY_TEAM_EMAIL
    OutboxMessage.objects.create(
        purpose=OutboxMessage.Purpose.CUSTOMER_ACKNOWLEDGEMENT,
        inquiry=inquiry,
        recipient=inquiry.email,
        subject="We received your Dede Expeditions enquiry",
        html_body=render_to_string("emails/acknowledgement.html", context),
        text_body=render_to_string("emails/acknowledgement.txt", context),
        reply_to=team_email,
    )
    OutboxMessage.objects.create(
        purpose=OutboxMessage.Purpose.TEAM_NOTIFICATION,
        inquiry=inquiry,
        recipient=team_email,
        subject=f"New Dede enquiry: {inquiry.full_name}",
        html_body=render_to_string("emails/team.html", context),
        text_body=render_to_string("emails/team.txt", context),
        reply_to=inquiry.email,
    )


def trigger_cloudflare_worker():
    """Ask the immediate-only Cloudflare Worker to process the committed outbox."""

    url = settings.CLOUDFLARE_EMAIL_WORKER_URL
    token = settings.CLOUDFLARE_WORKER_TOKEN
    if not url or not token:
        logger.warning("Cloudflare email worker is not configured; outbox remains pending.")
        return False
    try:
        response = requests.post(
            url,
            headers={"X-Worker-Token": token, "Accept": "application/json"},
            timeout=(2, 5),
        )
        response.raise_for_status()
        return True
    except requests.RequestException:
        logger.exception("Immediate Cloudflare email worker trigger failed.")
        return False


def claim_next():
    """Lease one eligible message so multiple workers cannot send it together."""

    now = timezone.now()
    eligible = Q(status=OutboxMessage.Status.PENDING, available_at__lte=now) | Q(
        status=OutboxMessage.Status.PROCESSING, lease_until__lt=now
    )
    OutboxMessage.objects.filter(
        status=OutboxMessage.Status.PROCESSING,
        lease_until__lt=now,
        attempts__gte=settings.OUTBOX_MAX_ATTEMPTS,
    ).update(status=OutboxMessage.Status.FAILED, lease_token=None, lease_until=None, last_error="RetryLimitReached")
    for message_id in OutboxMessage.objects.filter(eligible, attempts__lt=settings.OUTBOX_MAX_ATTEMPTS).values_list("pk", flat=True)[:20]:
        token = uuid.uuid4()
        with transaction.atomic():
            changed = OutboxMessage.objects.filter(eligible, pk=message_id, attempts__lt=settings.OUTBOX_MAX_ATTEMPTS).update(
                status=OutboxMessage.Status.PROCESSING,
                attempts=F("attempts") + 1,
                lease_token=token,
                lease_until=now + timedelta(seconds=settings.OUTBOX_LEASE_SECONDS),
                last_error="",
            )
            if changed:
                return OutboxMessage.objects.get(pk=message_id, lease_token=token)
    return None


def deliver(message):
    """Send a leased message and protect against stale worker updates."""

    email = EmailMultiAlternatives(
        subject=message.subject,
        body=message.text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[message.recipient],
        reply_to=[message.reply_to] if message.reply_to else None,
    )
    email.attach_alternative(message.html_body, "text/html")
    try:
        email.send(fail_silently=False)
    except Exception as exc:
        owned = OutboxMessage.objects.filter(
            pk=message.pk,
            lease_token=message.lease_token,
            status=OutboxMessage.Status.PROCESSING,
        )
        delay_minutes = 2 ** max(message.attempts - 1, 0)
        owned.update(
            status=OutboxMessage.Status.FAILED if message.attempts >= settings.OUTBOX_MAX_ATTEMPTS else OutboxMessage.Status.PENDING,
            available_at=timezone.now() + timedelta(minutes=delay_minutes),
            lease_until=None,
            lease_token=None,
            last_error=exc.__class__.__name__,
        )
        return False

    provider_id = getattr(getattr(email, "anymail_status", None), "message_id", "") or ""
    updated = OutboxMessage.objects.filter(
        pk=message.pk,
        lease_token=message.lease_token,
        status=OutboxMessage.Status.PROCESSING,
    ).update(
        status=OutboxMessage.Status.SENT,
        sent_at=timezone.now(),
        provider_message_id=provider_id,
        lease_until=None,
        lease_token=None,
        last_error="",
    )
    return bool(updated)


def process_batch(limit=25):
    processed = 0
    sent = 0
    failed = 0
    for _ in range(limit):
        message = claim_next()
        if not message:
            break
        processed += 1
        if deliver(message):
            sent += 1
        else:
            failed += 1
    WorkerHeartbeat.objects.update_or_create(
        name="cloudflare-email-worker",
        defaults={"last_seen_at": timezone.now(), "processed_count": sent, "last_error": "" if failed == 0 else "delivery_failed"},
    )
    return {"processed": processed, "sent": sent, "failed": failed}
