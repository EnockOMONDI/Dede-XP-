"""Public website routes for the first server-rendered Dede release."""

import json
import uuid

from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode

from inquiries.forms import InquiryForm
from inquiries.services import IdempotencyConflict, RateLimited, create_inquiry
from travel.models import Destination, Experience
from .content import CONTENT_PAGES, SUBPAGE_CONTENT, section as content_section
from .context_processors import navigation
from .editorial import PLANNING, SOURCES
from .journal import ARTICLES

def home(request):
    return render(request, "website/home.html")


SERVICE_FORMS = {
    "safari": "tours-safaris",
    "tembea": "tours-safaris",
    "joining": "tours-safaris",
    "international": "quote",
    "mice": "mice",
    "student": "student-travel",
    "support": "support-services",
    "partner": "travel-agents",
}

PARENT_PAGES = {
    "nav_tours": ("Tours and safaris", "tours_safaris"),
    "nav_international": ("International trips", "international_trips"),
    "nav_mice": ("MICE and corporate travel", "mice"),
    "nav_student": ("Student travel", "student_travel"),
    "nav_support": ("Travel support", "travel_support"),
}

SPECIALIST_FORMS = {
    "air_charter": "flights",
    "ground_transport": "transfers",
    "travel_documents": "visa-advisory",
}


def content_page(request, key):
    page = dict({**CONTENT_PAGES, **SUBPAGE_CONTENT}[key])
    if key in PLANNING:
        heading, guide, preparation, details, question, answer = PLANNING[key]
        page["sections"] = [*page["sections"], content_section(heading, guide), content_section(preparation, details)]
        page["faqs"] = [*page["faqs"], (question, answer)]
    if key == "services":
        page["related"] = (("Student travel", "student_travel"), ("International trips", "international_trips"), ("Travel agents", "travel_agents"))
    for group, links in navigation(request).items():
        parent = PARENT_PAGES[group]
        if any(route == key for _, route, _ in links):
            page["parent"] = parent
        if parent[1] == key or (key == "student" and group == "nav_student"):
            page["related"] = [(label, route) for label, route, _ in links]
    page["specialist_form"] = SPECIALIST_FORMS.get(key)
    return render_editorial(request, page, SOURCES.get(key, ()))


def render_editorial(request, page, sources=()):
    service = page.get("specialist_form") or SERVICE_FORMS.get(page["cta_url"])
    if service:
        page["cta_href"] = reverse("service_request", args=[service]) + "?" + urlencode({"topic": page["title"]})
    else:
        page["cta_href"] = reverse(page["cta_url"])
    page["sources"] = sources
    if page["faqs"]:
        page["faq_schema"] = json.dumps(
            {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
                    for question, answer in page["faqs"]
                ],
            }
        ).replace("<", "\\u003c")
    else:
        page["faq_schema"] = ""
    return render(request, "website/content_page.html", {"page": page})


def section(request, key):
    return content_page(request, key)


def about(request):
    return section(request, "about")


def services(request):
    return section(request, "services")


def mice(request):
    return section(request, "mice")


def student_travel(request):
    return section(request, "student")


def travel_support(request):
    return section(request, "travel_support")


def travel_agents(request):
    return section(request, "travel_agents")


def careers(request):
    return section(request, "careers")


def blog(request):
    return render(request, "website/journal.html", {"articles": ARTICLES})


def article(request, slug):
    if slug not in ARTICLES:
        raise Http404
    page, sources = ARTICLES[slug]
    return render_editorial(request, {**page, "parent": ("Dede journal", "blog")}, sources)


def faq(request):
    return section(request, "faq")


def subpage(request, key):
    return content_page(request, key)


def contact(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            try:
                create_inquiry(
                    data=form.inquiry_data(),
                    submission_key=form.cleaned_data["submission_key"],
                    ip_address=request.META.get("REMOTE_ADDR", "unknown"),
                )
            except RateLimited:
                form.add_error(None, "Please wait before sending another enquiry.")
            except IdempotencyConflict:
                form.add_error(None, "This submission reference was already used for different details.")
            else:
                return redirect("enquiry_success")
    else:
        initial = {"submission_key": uuid.uuid4()}
        if slug := request.GET.get("experience", "")[:220]:
            experience = Experience.objects.filter(slug=slug, is_active=True).first()
            if experience:
                initial["selected_interest"] = experience.name[:160]
        if slug := request.GET.get("destination", "")[:220]:
            destination = Destination.objects.filter(slug=slug, is_active=True).first()
            if destination:
                initial["destination"] = destination.name[:160]
        form = InquiryForm(initial=initial)
    return render(request, "website/contact.html", {"form": form})


def enquiry_success(request):
    return render(request, "website/enquiry_success.html")
