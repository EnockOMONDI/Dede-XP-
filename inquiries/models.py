import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from travel.models import Destination, Package


class Inquiry(models.Model):
    class Kind(models.TextChoices):
        GENERAL = "general", "General travel"
        SAFARI = "safari", "Safari or Kenya getaway"
        PACKAGE = "package", "Package or itinerary"
        CORPORATE = "corporate", "Corporate travel or retreat"
        EVENT = "event", "Event or conference"
        STUDENT = "student", "Student travel"
        SUPPORT = "support", "Travel support"
        PARTNER = "partner", "Travel-agent partnership"

    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACTED = "contacted", "Contacted"
        QUOTED = "quoted", "Quoted"
        WON = "won", "Won"
        CLOSED = "closed", "Closed"
        SPAM = "spam", "Spam"

    reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    kind = models.CharField(max_length=15, choices=Kind.choices, default=Kind.GENERAL)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    organization = models.CharField(max_length=160, blank=True)
    message = models.TextField(max_length=5000)
    selected_interest = models.CharField(max_length=160, blank=True)
    selection_snapshot = models.JSONField(default=dict, editable=False)
    destination = models.CharField(max_length=160, blank=True)
    origin = models.CharField(max_length=160, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    adults = models.PositiveSmallIntegerField(default=1)
    children = models.PositiveSmallIntegerField(default=0)
    rooms = models.PositiveSmallIntegerField(default=1)
    budget = models.CharField(max_length=160, blank=True)
    privacy_consent = models.BooleanField()
    consent_version = models.CharField(max_length=30, default="enquiry-v1", editable=False)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW, db_index=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        limit_choices_to={"is_staff": True},
    )
    internal_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=Q(adults__gte=1) & Q(adults__lte=100), name="inquiry_adult_bounds"),
            models.CheckConstraint(condition=Q(children__gte=0) & Q(children__lte=100), name="inquiry_child_bounds"),
            models.CheckConstraint(condition=Q(rooms__gte=1) & Q(rooms__lte=50), name="inquiry_room_bounds"),
            models.CheckConstraint(condition=Q(privacy_consent=True), name="inquiry_consent_required"),
            models.CheckConstraint(
                condition=Q(start_date__isnull=True)
                | Q(end_date__isnull=True)
                | Q(end_date__gte=F("start_date")),
                name="inquiry_dates_ordered",
            ),
        ]

    def __str__(self):
        return f"{self.reference} — {self.full_name}"


class InquiryEvent(models.Model):
    inquiry = models.ForeignKey(Inquiry, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    from_status = models.CharField(max_length=12, blank=True)
    to_status = models.CharField(max_length=12)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class ServiceRequest(models.Model):
    class Type(models.TextChoices):
        SAFARI = "safari", "Tours and safaris"
        PACKAGE = "package", "Package enquiry"
        MICE = "mice", "MICE and corporate travel"
        STUDENT = "student", "Student travel"
        SUPPORT = "support", "Travel support"
        HOTEL = "hotel", "Hotels and accommodation"
        FLIGHT = "flight", "Flights and charter"
        TRANSFER = "transfer", "Transfers and ground transport"
        VISA = "visa", "Visa and travel documents"
        PARTNER = "partner", "Travel-agent partnership"
        QUOTE = "quote", "Quote request"

    inquiry = models.OneToOneField(Inquiry, on_delete=models.CASCADE, related_name="service_request")
    service_type = models.CharField(max_length=20, choices=Type.choices, db_index=True)
    package = models.ForeignKey(Package, null=True, blank=True, on_delete=models.SET_NULL, related_name="service_requests")
    destination = models.ForeignKey(Destination, null=True, blank=True, on_delete=models.SET_NULL, related_name="service_requests")
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_service_type_display()} — {self.inquiry.full_name}"


class NewsletterSubscription(models.Model):
    email = models.EmailField(unique=True)
    privacy_consent = models.BooleanField(default=True)
    source = models.CharField(max_length=80, default="website")
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email


class SubmissionKey(models.Model):
    key = models.UUIDField(unique=True)
    fingerprint = models.CharField(max_length=64)
    inquiry = models.OneToOneField(Inquiry, null=True, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)


class RateBucket(models.Model):
    key = models.CharField(max_length=64)
    window = models.BigIntegerField()
    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["key", "window"], name="unique_rate_window")]
