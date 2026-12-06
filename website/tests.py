from django.test import TestCase
from django.urls import reverse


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
