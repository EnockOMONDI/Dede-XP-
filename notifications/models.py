import uuid

from django.db import models

from inquiries.models import Inquiry


class OutboxMessage(models.Model):
    class Purpose(models.TextChoices):
        CUSTOMER_ACKNOWLEDGEMENT = "customer_acknowledgement", "Customer acknowledgement"
        TEAM_NOTIFICATION = "team_notification", "Team notification"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    purpose = models.CharField(max_length=32, choices=Purpose.choices)
    inquiry = models.ForeignKey(Inquiry, on_delete=models.CASCADE, related_name="outbox_messages")
    recipient = models.EmailField()
    subject = models.CharField(max_length=255)
    html_body = models.TextField()
    text_body = models.TextField()
    reply_to = models.EmailField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING, db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    available_at = models.DateTimeField(auto_now_add=True, db_index=True)
    lease_token = models.UUIDField(null=True, blank=True, editable=False)
    lease_until = models.DateTimeField(null=True, blank=True, editable=False)
    provider_message_id = models.CharField(max_length=255, blank=True)
    last_error = models.CharField(max_length=255, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["available_at", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["inquiry", "purpose"], name="one_outbox_message_per_purpose"),
        ]

    def __str__(self):
        return f"{self.purpose} to {self.recipient} ({self.status})"


class WorkerHeartbeat(models.Model):
    name = models.CharField(max_length=80, unique=True)
    last_seen_at = models.DateTimeField()
    processed_count = models.PositiveIntegerField(default=0)
    last_error = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return self.name
