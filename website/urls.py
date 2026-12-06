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
    path("blog/<slug:slug>/", views.article, name="journal_article"),
    path("faq/", views.faq, name="faq"),
    path("contact/", views.contact, name="contact"),
    # Tours and safaris
    path("services/tours-safaris/non-resident/", views.subpage, {"key": "safari_non_resident"}, name="safari_non_resident"),
    path("services/tours-safaris/tembea-kenya/", views.subpage, {"key": "tembea_kenya"}, name="tembea_kenya"),
    path("services/tours-safaris/joining-safaris/", views.subpage, {"key": "joining_safaris"}, name="joining_safaris"),
    # International trips
    path("international-trips/africa/", views.subpage, {"key": "international_africa"}, name="international_africa"),
    path("international-trips/middle-east/", views.subpage, {"key": "international_middle_east"}, name="international_middle_east"),
    path("international-trips/asia/", views.subpage, {"key": "international_asia"}, name="international_asia"),
    path("international-trips/europe/", views.subpage, {"key": "international_europe"}, name="international_europe"),
    path("international-trips/honeymoons/", views.subpage, {"key": "international_honeymoons"}, name="international_honeymoons"),
    path("international-trips/festive-offers/", views.subpage, {"key": "international_festive"}, name="international_festive"),
    # MICE and corporate travel
    path("services/mice/meetings/", views.subpage, {"key": "mice_meetings"}, name="mice_meetings"),
    path("services/mice/incentive-travel/", views.subpage, {"key": "incentive_travel"}, name="incentive_travel"),
    path("services/mice/conferences/", views.subpage, {"key": "conferences"}, name="conferences"),
    path("services/mice/events-exhibitions/", views.subpage, {"key": "events_exhibitions"}, name="events_exhibitions"),
    path("services/mice/the-savannah/", views.subpage, {"key": "the_savannah"}, name="the_savannah"),
    path("services/mice/bleisure-extensions/", views.subpage, {"key": "bleisure_extensions"}, name="bleisure_extensions"),
    # Student travel
    path("services/student-travel/school-getaways/", views.subpage, {"key": "student_school_getaways"}, name="student_school_getaways"),
    path("services/student-travel/educational-day-trips/", views.subpage, {"key": "educational_day_trips"}, name="educational_day_trips"),
    path("services/student-travel/world-scholars-cup/", views.subpage, {"key": "world_scholars_cup"}, name="world_scholars_cup"),
    path("services/student-travel/model-united-nations/", views.subpage, {"key": "model_united_nations"}, name="model_united_nations"),
    path("services/student-travel/coding-robotics/", views.subpage, {"key": "coding_robotics"}, name="coding_robotics"),
    path("services/student-travel/spain-football-camp/", views.subpage, {"key": "spain_football"}, name="spain_football"),
    path("services/student-travel/spain-basketball-program/", views.subpage, {"key": "spain_basketball"}, name="spain_basketball"),
    path("services/student-travel/spain-ski-switzerland/", views.subpage, {"key": "spain_ski"}, name="spain_ski"),
    path("services/student-travel/cultural-exchanges/", views.subpage, {"key": "cultural_exchanges"}, name="cultural_exchanges"),
    # Travel support
    path("services/support-services/air-charter/", views.subpage, {"key": "air_charter"}, name="air_charter"),
    path("services/support-services/ground-transport-logistics/", views.subpage, {"key": "ground_transport"}, name="ground_transport"),
    path("services/support-services/airport-meet-assist/", views.subpage, {"key": "airport_meet_assist"}, name="airport_meet_assist"),
    path("services/support-services/sgr-rail-travel/", views.subpage, {"key": "sgr_rail"}, name="sgr_rail"),
    path("services/support-services/travel-documents-visas/", views.subpage, {"key": "travel_documents"}, name="travel_documents"),
    path("enquire/<slug:service_type>/", service_views.service_request, name="service_request"),
    path("enquire/success/<slug:service_type>/", service_views.service_success, name="service_inquiry_success"),
    path("newsletter/subscribe/", service_views.newsletter, name="newsletter_subscribe"),
    path("newsletter/success/", service_views.newsletter_success, name="newsletter_success"),
    path("enquiry/success/", views.enquiry_success, name="enquiry_success"),
]
