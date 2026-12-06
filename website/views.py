"""Public website routes for the first server-rendered Dede release."""

import uuid

from django.conf import settings
from django.shortcuts import redirect, render

from inquiries.forms import InquiryForm
from inquiries.services import IdempotencyConflict, RateLimited, create_inquiry

PAGE_CONTENT = {
    "about": {
        "eyebrow": "ABOUT DEDE",
        "title": "Kenya, experienced with a difference",
        "intro": "Dede Expeditions is a Nairobi-based destination management company for meaningful journeys, business travel, and dependable on-ground support.",
        "body": "This page is now served by Django. Approved business content will move into the travel catalogue and site settings during the data integration phase.",
    },
    "services": {
        "eyebrow": "WHAT WE DO",
        "title": "Travel services designed around your purpose",
        "intro": "From MICE programmes and experiential safaris to travel logistics, Dede brings destination knowledge and operational detail together.",
        "body": "Services will become staff-managed catalogue records after the Dede models are implemented.",
    },
    "tours": {
        "eyebrow": "TOURS & SAFARIS",
        "title": "Go beyond the ordinary safari",
        "intro": "Discover wildlife, culture, conservation, landscapes, and the people who make Kenya unforgettable.",
        "body": "Safari experiences and published packages will be loaded from the travel app in the next data phase.",
    },
    "international": {
        "eyebrow": "INTERNATIONAL TRIPS",
        "title": "Journeys beyond Kenya",
        "intro": "Curated travel across Africa, the Middle East, Asia, Europe, and romantic destinations.",
        "body": "International destination records will be added only after the core Dede Kenya catalogue is approved.",
    },
    "mice": {
        "eyebrow": "MICE & CORPORATE TRAVEL",
        "title": "Business travel, handled locally",
        "intro": "Meetings, incentives, conferences, exhibitions, retreats, and delegate logistics across Kenya.",
        "body": "MICE enquiry fields and service records will be connected to the database-backed workflow in the enquiry phase.",
    },
    "student": {
        "eyebrow": "STUDENT TRAVEL",
        "title": "Learning beyond the classroom",
        "intro": "Educational day trips, school getaways, academic competitions, exchanges, and sports programmes.",
        "body": "Student travel categories are currently route-ready and will receive approved content through the travel catalogue.",
    },
    "support": {
        "eyebrow": "TRAVEL SUPPORT",
        "title": "Reliable logistics on the ground",
        "intro": "Ground transport, meet-and-assist, flights, rail travel, travel documents, and destination support.",
        "body": "Support services will be connected to enquiry forms and internal operations after the enquiry app is introduced.",
    },
    "destinations": {
        "eyebrow": "DESTINATIONS",
        "title": "Start with the places that call you",
        "intro": "Kenya’s coast, conservancies, cities, landscapes, and communities are the foundation of every Dede journey.",
        "body": "Destination pages will become database-backed once the travel models are created.",
    },
    "experiences": {
        "eyebrow": "EXPERIENCES",
        "title": "Travel deeper into Kenya",
        "intro": "Signature journeys shaped around wildlife, culture, conservation, heritage, food, and human connection.",
        "body": "Experience records will replace the current JavaScript content arrays after catalogue implementation.",
    },
    "travel_agents": {
        "eyebrow": "TRAVEL TRADE PARTNERS",
        "title": "Your Kenya DMC partner on the ground",
        "intro": "Fast quotations, reliable ground handling, local knowledge, and professional support for international travel partners.",
        "body": "Partner enquiries will use the unified enquiry model and the transactional email outbox.",
    },
    "careers": {
        "eyebrow": "CAREERS",
        "title": "Work with the Dede team",
        "intro": "This route is ready for an approved careers workflow.",
        "body": "Job applications are intentionally not implemented until their storage, privacy, and email requirements are confirmed.",
    },
    "blog": {
        "eyebrow": "TRAVEL GUIDES",
        "title": "Stories from the road",
        "intro": "A future home for approved Dede travel guides, destination notes, and field stories.",
        "body": "Articles will be managed through the travel app after the catalogue phase.",
    },
    "faq": {
        "eyebrow": "FAQ",
        "title": "Questions before you travel",
        "intro": "Frequently asked questions will be linked to services and destinations as the content catalogue is built.",
        "body": "Only approved answers will be published.",
    },
}


def home(request):
    return render(request, "website/home.html")


def section(request, key):
    return render(request, "website/section.html", {"page": PAGE_CONTENT[key]})


def about(request):
    return section(request, "about")


def services(request):
    return section(request, "services")


def tours_safaris(request):
    return section(request, "tours")


def mice(request):
    return section(request, "mice")


def student_travel(request):
    return section(request, "student")


def travel_support(request):
    return section(request, "support")


def international_trips(request):
    return section(request, "international")


def destinations(request):
    return section(request, "destinations")


def experiences(request):
    return section(request, "experiences")


def travel_agents(request):
    return section(request, "travel_agents")


def careers(request):
    return section(request, "careers")


def blog(request):
    return section(request, "blog")


def faq(request):
    return section(request, "faq")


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
        form = InquiryForm(initial={"submission_key": uuid.uuid4()})
    return render(request, "website/contact.html", {"form": form})


def enquiry_success(request):
    return render(request, "website/enquiry_success.html")
