from django.test import TestCase
from django.urls import reverse

from .models import NewsletterSubscription, ServiceRequest
from travel.models import Destination, Package, PackageCategory


class ServiceFormTests(TestCase):
    def setUp(self):
        self.destination = Destination.objects.create(name="Maasai Mara", slug="maasai-mara", destination_type=Destination.Type.PLACE)
        self.category = PackageCategory.objects.create(name="Safaris", slug="safaris")
        self.package = Package.objects.create(
            name="Mara Discovery", slug="mara-discovery", description="A published safari.", category=self.category,
            main_destination=self.destination, duration_days=4, duration_nights=3, adult_price=250000,
            status=Package.Status.PUBLISHED,
        )

    def test_safari_request_is_persisted_with_typed_details(self):
        response = self.client.post(reverse("service_request", kwargs={"service_type": "tours-safaris"}), {
            "full_name": "Amina Otieno", "email": "amina@example.com", "phone": "+254700000000", "organization": "",
            "privacy_consent": "on", "website": "", "submission_key": "11111111-1111-1111-1111-111111111111",
            "package": str(self.package.pk), "destination": str(self.destination.pk), "start_date": "2027-01-10",
            "end_date": "2027-01-14", "adults": "2", "children": "1", "budget": "KES 300000", "travel_style": "Wildlife",
            "notes": "Please include a family-friendly pace.",
        }, HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 302)
        service = ServiceRequest.objects.get()
        self.assertEqual(service.service_type, ServiceRequest.Type.SAFARI)
        self.assertEqual(service.package, self.package)
        self.assertEqual(service.details["adults"], 2)

    def test_specialized_form_requires_required_organization(self):
        response = self.client.post(reverse("service_request", kwargs={"service_type": "mice"}), {
            "full_name": "Amina Otieno", "email": "amina@example.com", "privacy_consent": "on", "website": "",
            "submission_key": "22222222-2222-2222-2222-222222222222", "event_type": "Conference",
            "event_dates": "June 2027", "attendee_count": "100", "venue": "", "budget": "", "notes": "Plan it.",
        }, HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Organization, school, or company is required")

    def test_newsletter_subscription_is_saved(self):
        response = self.client.post(reverse("newsletter_subscribe"), {
            "email": "traveller@example.com", "privacy_consent": "on", "website": "",
        }, HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(NewsletterSubscription.objects.filter(email="traveller@example.com").exists())
