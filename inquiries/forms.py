import uuid

from django import forms
from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_date

from .models import Inquiry
from travel.models import Destination, Package


class InquiryForm(forms.Form):
    """Public enquiry form with server-side validation for every submitted field."""

    full_name = forms.CharField(max_length=120)
    email = forms.EmailField(max_length=254)
    phone = forms.CharField(max_length=30, required=False)
    organization = forms.CharField(max_length=160, required=False)
    kind = forms.ChoiceField(choices=Inquiry.Kind.choices)
    selected_interest = forms.CharField(max_length=160, required=False)
    destination = forms.CharField(max_length=160, required=False)
    origin = forms.CharField(max_length=160, required=False)
    start_date = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    end_date = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    adults = forms.IntegerField(min_value=1, max_value=100, initial=1)
    children = forms.IntegerField(min_value=0, max_value=100, initial=0)
    rooms = forms.IntegerField(min_value=1, max_value=50, initial=1)
    budget = forms.CharField(max_length=160, required=False)
    message = forms.CharField(max_length=5000, widget=forms.Textarea)
    privacy_consent = forms.BooleanField(required=True)
    website = forms.CharField(required=False, widget=forms.HiddenInput)
    submission_key = forms.UUIDField(required=False, widget=forms.HiddenInput)

    def clean_full_name(self):
        return " ".join(self.cleaned_data["full_name"].split())

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_website(self):
        value = self.cleaned_data["website"].strip()
        if value:
            raise ValidationError("Invalid submission.")
        return value

    def clean_submission_key(self):
        return self.cleaned_data.get("submission_key") or uuid.uuid4()

    def clean(self):
        cleaned = super().clean()
        start_date = cleaned.get("start_date")
        end_date = cleaned.get("end_date")
        if start_date and end_date and end_date < start_date:
            self.add_error("end_date", "End date cannot be before the start date.")
        if cleaned.get("kind") in {Inquiry.Kind.CORPORATE, Inquiry.Kind.EVENT, Inquiry.Kind.STUDENT, Inquiry.Kind.PARTNER} and not cleaned.get("organization"):
            self.add_error("organization", "Organization, school, or company is required for this enquiry type.")
        return cleaned

    def inquiry_data(self):
        data = dict(self.cleaned_data)
        data.pop("website", None)
        data.pop("submission_key", None)
        data["selection_snapshot"] = {
            "selected_interest": data.get("selected_interest", ""),
            "destination": data.get("destination", ""),
        }
        return data


class ServiceRequestForm(forms.Form):
    """Shared secure base for typed Dede sales and service requests."""

    inquiry_kind = Inquiry.Kind.GENERAL
    service_type = "general"

    full_name = forms.CharField(max_length=120)
    email = forms.EmailField(max_length=254)
    phone = forms.CharField(max_length=30, required=False)
    organization = forms.CharField(max_length=160, required=False)
    privacy_consent = forms.BooleanField(required=True)
    website = forms.CharField(required=False, widget=forms.HiddenInput)
    submission_key = forms.UUIDField(required=False)

    def clean_full_name(self):
        return " ".join(self.cleaned_data["full_name"].split())

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_website(self):
        value = self.cleaned_data["website"].strip()
        if value:
            raise ValidationError("Invalid submission.")
        return value

    def clean_submission_key(self):
        return self.cleaned_data.get("submission_key") or uuid.uuid4()

    def clean(self):
        cleaned = super().clean()
        if self.inquiry_kind in {Inquiry.Kind.CORPORATE, Inquiry.Kind.EVENT, Inquiry.Kind.STUDENT, Inquiry.Kind.PARTNER} and not cleaned.get("organization"):
            self.add_error("organization", "Organization, school, or company is required for this enquiry type.")
        return cleaned

    def inquiry_data(self):
        cleaned = dict(self.cleaned_data)
        cleaned.pop("website", None)
        cleaned.pop("submission_key", None)
        cleaned.pop("privacy_consent", None)
        details = self.payload()
        selected_interest = self.service_type.replace("-", " ").title()
        destination = details.get("destination", "")
        message = details.get("notes") or details.get("message") or f"{selected_interest} request from {cleaned['full_name']}"
        return {
            "full_name": cleaned["full_name"],
            "email": cleaned["email"],
            "phone": cleaned.get("phone", ""),
            "organization": cleaned.get("organization", ""),
            "kind": self.inquiry_kind,
            "selected_interest": selected_interest,
            "destination": str(destination),
            "origin": str(details.get("origin", "")),
            "start_date": details.get("start_date"),
            "end_date": details.get("end_date"),
            "adults": details.get("adults") or 1,
            "children": details.get("children") or 0,
            "rooms": details.get("rooms") or 1,
            "budget": str(details.get("budget", "")),
            "message": message,
            "privacy_consent": True,
            "selection_snapshot": {"service_type": self.service_type, "selected_interest": selected_interest, "destination": str(destination)},
        }

    def payload(self):
        excluded = {"full_name", "email", "phone", "organization", "privacy_consent", "website", "submission_key"}
        def safe(value):
            if hasattr(value, "pk"):
                return {"id": value.pk, "name": str(value)}
            if hasattr(value, "isoformat"):
                return value.isoformat()
            return value

        return {key: safe(value) for key, value in self.cleaned_data.items() if key not in excluded}


class SafariRequestForm(ServiceRequestForm):
    service_type = "safari"
    inquiry_kind = Inquiry.Kind.SAFARI
    package = forms.ModelChoiceField(queryset=Package.objects.filter(status=Package.Status.PUBLISHED), required=False)
    destination = forms.ModelChoiceField(queryset=Destination.objects.filter(is_active=True), required=False)
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    adults = forms.IntegerField(min_value=1, max_value=100, initial=1)
    children = forms.IntegerField(min_value=0, max_value=100, initial=0)
    budget = forms.CharField(max_length=160, required=False)
    travel_style = forms.CharField(max_length=160, required=False)
    notes = forms.CharField(max_length=5000, required=False, widget=forms.Textarea)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("start_date") and cleaned.get("end_date") and cleaned["end_date"] < cleaned["start_date"]:
            self.add_error("end_date", "End date cannot be before the start date.")
        if cleaned.get("package") and not cleaned.get("destination"):
            cleaned["destination"] = cleaned["package"].main_destination
        return cleaned


class PackageRequestForm(SafariRequestForm):
    service_type = "package"
    inquiry_kind = Inquiry.Kind.PACKAGE
    package = forms.ModelChoiceField(queryset=Package.objects.filter(status=Package.Status.PUBLISHED), required=True)


class MICERequestForm(ServiceRequestForm):
    service_type = "mice"
    inquiry_kind = Inquiry.Kind.CORPORATE
    event_type = forms.CharField(max_length=160)
    event_dates = forms.CharField(max_length=160)
    attendee_count = forms.IntegerField(min_value=1, max_value=100000)
    venue = forms.CharField(max_length=200, required=False)
    budget = forms.CharField(max_length=160, required=False)
    notes = forms.CharField(max_length=5000, widget=forms.Textarea)


class StudentRequestForm(ServiceRequestForm):
    service_type = "student"
    inquiry_kind = Inquiry.Kind.STUDENT
    trip_type = forms.CharField(max_length=160)
    student_count = forms.IntegerField(min_value=1, max_value=100000)
    destination = forms.CharField(max_length=160)
    travel_dates = forms.CharField(max_length=160)
    notes = forms.CharField(max_length=5000, widget=forms.Textarea)


class SupportRequestForm(ServiceRequestForm):
    service_type = "support"
    inquiry_kind = Inquiry.Kind.SUPPORT
    support_service = forms.CharField(max_length=160)
    origin = forms.CharField(max_length=160, required=False)
    destination = forms.CharField(max_length=160, required=False)
    travel_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    travelers = forms.IntegerField(min_value=1, max_value=1000, initial=1)
    notes = forms.CharField(max_length=5000, widget=forms.Textarea)


class HotelRequestForm(SupportRequestForm):
    service_type = "hotel"
    support_service = forms.CharField(max_length=160, initial="Hotel accommodation")
    check_in = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    check_out = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    rooms = forms.IntegerField(min_value=1, max_value=100, initial=1)


class FlightRequestForm(SupportRequestForm):
    service_type = "flight"
    support_service = forms.CharField(max_length=160, initial="Flight or charter coordination")
    return_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))


class TransferRequestForm(SupportRequestForm):
    service_type = "transfer"
    support_service = forms.CharField(max_length=160, initial="Ground transfer and logistics")
    pickup_time = forms.TimeField(required=False, widget=forms.TimeInput(attrs={"type": "time"}))


class VisaRequestForm(ServiceRequestForm):
    service_type = "visa"
    inquiry_kind = Inquiry.Kind.SUPPORT
    nationality = forms.CharField(max_length=120)
    destination = forms.CharField(max_length=160)
    intended_travel_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    assistance_required = forms.CharField(max_length=5000, widget=forms.Textarea)
    notes = forms.CharField(max_length=3000, required=False, widget=forms.Textarea)


class PartnerRequestForm(ServiceRequestForm):
    service_type = "partner"
    inquiry_kind = Inquiry.Kind.PARTNER
    company = forms.CharField(max_length=200)
    client_profile = forms.CharField(max_length=5000, widget=forms.Textarea)
    destination = forms.CharField(max_length=160)
    travel_dates = forms.CharField(max_length=160, required=False)
    group_size = forms.IntegerField(min_value=1, max_value=100000, required=False)
    notes = forms.CharField(max_length=5000, widget=forms.Textarea)


class QuoteRequestForm(SafariRequestForm):
    service_type = "quote"
    inquiry_kind = Inquiry.Kind.GENERAL
    travel_style = forms.CharField(max_length=160, required=False)


class NewsletterForm(forms.Form):
    email = forms.EmailField(max_length=254)
    privacy_consent = forms.BooleanField(required=True)
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_website(self):
        value = self.cleaned_data["website"].strip()
        if value:
            raise ValidationError("Invalid submission.")
        return value
