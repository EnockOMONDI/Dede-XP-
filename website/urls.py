from django.urls import path

from . import views
from . import catalogue_views
from inquiries import service_views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("services/tours-safaris/", catalogue_views.tours_safaris, name="tours_safaris"),
    path("services/mice/", views.mice, name="mice"),
    path("services/student-travel/", views.student_travel, name="student_travel"),
    path("services/support-services/", views.travel_support, name="travel_support"),
    path("international-trips/", catalogue_views.international_trips, name="international_trips"),
    path("packages/", catalogue_views.package_list, name="packages"),
    path("packages/<slug:slug>/gallery/", catalogue_views.package_gallery, name="package_gallery"),
    path("packages/<slug:slug>/", catalogue_views.package_detail, name="package_detail"),
    path("collections/<slug:slug>/", catalogue_views.collection_detail, name="collection_detail"),
    path("destinations/", catalogue_views.destinations, name="destinations"),
    path("destinations/<slug:slug>/", catalogue_views.destination_detail, name="destination_detail"),
    path("experiences/", catalogue_views.experiences, name="experiences"),
    path("travel-agents/", views.travel_agents, name="travel_agents"),
    path("careers/", views.careers, name="careers"),
    path("blog/", views.blog, name="blog"),
    path("faq/", views.faq, name="faq"),
    path("contact/", views.contact, name="contact"),
    path("enquire/<slug:service_type>/", service_views.service_request, name="service_request"),
    path("enquire/success/<slug:service_type>/", service_views.service_success, name="service_inquiry_success"),
    path("newsletter/subscribe/", service_views.newsletter, name="newsletter_subscribe"),
    path("newsletter/success/", service_views.newsletter_success, name="newsletter_success"),
    path("enquiry/success/", views.enquiry_success, name="enquiry_success"),
]
