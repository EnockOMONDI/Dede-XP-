import uuid

from django.http import Http404
from django.shortcuts import redirect, render

from .forms import (
    FlightRequestForm,
    HotelRequestForm,
    MICERequestForm,
    NewsletterForm,
    PackageRequestForm,
    PartnerRequestForm,
    QuoteRequestForm,
    SafariRequestForm,
    StudentRequestForm,
    SupportRequestForm,
    TransferRequestForm,
    VisaRequestForm,
)
from .services import IdempotencyConflict, RateLimited, create_service_request, subscribe_to_newsletter


FORM_CONFIG = {
    "tours-safaris": (SafariRequestForm, "Tours and safaris", "Tell us where you want to go, when you want to travel, and what kind of Kenya you want to experience."),
    "package": (PackageRequestForm, "Enquire about a package", "Tell our specialists what you would like to know about this published journey."),
    "mice": (MICERequestForm, "MICE and corporate travel", "Share the shape of your event and our team will help turn it into a well-run Kenya programme."),
    "student-travel": (StudentRequestForm, "Student travel", "Tell us about the group, learning goal, dates, and destination you have in mind."),
    "support-services": (SupportRequestForm, "Travel support", "Request reliable on-ground support for the moving parts of your journey."),
    "hotels": (HotelRequestForm, "Hotel accommodation", "Share your stay requirements and we will recommend suitable options."),
    "flights": (FlightRequestForm, "Flights and charter", "Tell us about your route and timing requirements."),
    "transfers": (TransferRequestForm, "Transfers and logistics", "Give us the route, date, timing, and group details."),
    "visa-advisory": (VisaRequestForm, "Visa and travel documents", "Tell us your nationality, destination, and the assistance you need. Do not submit passport scans through this form."),
    "travel-agents": (PartnerRequestForm, "Travel-agent partnership", "Tell us about your clients and the Kenya programme you are planning."),
    "quote": (QuoteRequestForm, "Request a quote", "Share the trip you have in mind and we will prepare suitable options."),
}


def service_request(request, service_type):
    if service_type not in FORM_CONFIG:
        raise Http404
    form_class, title, description = FORM_CONFIG[service_type]
    initial = {"submission_key": uuid.uuid4()}
    topic = " ".join(request.GET.get("topic", "").split())[:160]
    if topic:
        for field in ("event_type", "trip_type", "travel_style", "support_service"):
            if field in form_class.base_fields:
                initial[field] = topic
                break
        else:
            if "notes" in form_class.base_fields:
                initial["notes"] = f"Service of interest: {topic}\n"
    if service_type == "package":
        initial["package"] = form_class.base_fields["package"].queryset.filter(
            slug=request.GET.get("package", "")[:220]
        ).first()
    form = form_class(request.POST if request.method == "POST" else None, initial=initial)
    if request.method == "POST" and form.is_valid():
        try:
            service, _ = create_service_request(form=form, ip_address=request.META.get("REMOTE_ADDR", "unknown"))
        except RateLimited:
            form.add_error(None, "Please wait before sending another request.")
        except IdempotencyConflict:
            form.add_error(None, "This submission reference was already used for different details.")
        else:
            return redirect("service_inquiry_success", service_type=service.service_type)
    return render(request, "website/service_form.html", {"form": form, "form_title": title, "form_description": description, "service_type": service_type})


def newsletter(request):
    form = NewsletterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            subscribe_to_newsletter(email=form.cleaned_data["email"], ip_address=request.META.get("REMOTE_ADDR", "unknown"))
        except RateLimited:
            form.add_error(None, "Please wait before subscribing again.")
        else:
            return redirect("newsletter_success")
    return render(request, "website/newsletter.html", {"form": form})


def service_success(request, service_type):
    return render(request, "website/service_success.html", {
        "title": "Your travel request has been received",
        "message": "The Dede team will review your brief and contact you using the details you provided.",
    })


def newsletter_success(request):
    return render(request, "website/service_success.html", {
        "title": "Thanks for subscribing",
        "message": "You signed up for travel ideas and updates from Dede Expeditions.",
    })
