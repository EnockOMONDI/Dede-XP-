from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("services/tours-safaris/", views.tours_safaris, name="tours_safaris"),
    path("services/mice/", views.mice, name="mice"),
    path("services/student-travel/", views.student_travel, name="student_travel"),
    path("services/support-services/", views.travel_support, name="travel_support"),
    path("international-trips/", views.international_trips, name="international_trips"),
    path("destinations/", views.destinations, name="destinations"),
    path("experiences/", views.experiences, name="experiences"),
    path("travel-agents/", views.travel_agents, name="travel_agents"),
    path("careers/", views.careers, name="careers"),
    path("blog/", views.blog, name="blog"),
    path("faq/", views.faq, name="faq"),
    path("contact/", views.contact, name="contact"),
    path("enquiry/success/", views.enquiry_success, name="enquiry_success"),
]
