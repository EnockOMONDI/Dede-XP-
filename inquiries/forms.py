import uuid

from django import forms
from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_date

from .models import Inquiry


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
