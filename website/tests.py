import uuid

from django.test import TestCase
from django.urls import reverse

from inquiries.models import Inquiry


class PublicRouteTests(TestCase):
    def test_home_renders_dede_template(self):
        response = self.client.get(reverse("home"), HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dede Expeditions")
        self.assertContains(response, 'id="heroImage"')

    def test_public_sections_render(self):
        for name in ("about", "services", "tours_safaris", "mice", "student_travel", "travel_support", "international_trips", "destinations", "experiences", "contact", "enquiry_success"):
            with self.subTest(name=name):
                response = self.client.get(reverse(name), HTTP_HOST="localhost")
                self.assertEqual(response.status_code, 200)

    def test_contact_post_creates_enquiry_and_redirects(self):
        response = self.client.post(
            reverse("contact"),
            {
                "full_name": "Amina Otieno",
                "email": "amina@example.com",
                "phone": "+254700000000",
                "organization": "",
                "kind": "safari",
                "selected_interest": "Kenya Family Safari",
                "destination": "Maasai Mara",
                "origin": "Nairobi",
                "start_date": "2027-01-10",
                "end_date": "2027-01-17",
                "adults": "2",
                "children": "1",
                "rooms": "1",
                "budget": "KES 300,000",
                "message": "Please help us plan this journey.",
                "privacy_consent": "on",
                "website": "",
                "submission_key": str(uuid.uuid4()),
            },
            HTTP_HOST="localhost",
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("enquiry_success"))
        self.assertEqual(Inquiry.objects.count(), 1)
