from django.test import TestCase
from django.urls import reverse

from travel.models import Destination, Package, PackageCategory, TravelCollection


class PublicCatalogueTests(TestCase):
    def setUp(self):
        self.country = Destination.objects.create(name="Kenya", slug="kenya", destination_type=Destination.Type.COUNTRY)
        self.mara = Destination.objects.create(
            name="Maasai Mara", slug="maasai-mara", destination_type=Destination.Type.PLACE, parent=self.country
        )
        self.category = PackageCategory.objects.create(name="Safaris", slug="safaris")
        self.collection = TravelCollection.objects.create(
            name="Kenya Safaris", slug="kenya-safaris", section=TravelCollection.Section.KENYA_SAFARI
        )
        self.package = Package.objects.create(
            name="Mara Discovery",
            slug="mara-discovery",
            subtitle="A four-day wildlife journey.",
            description="A published safari through the Maasai Mara.",
            category=self.category,
            main_destination=self.mara,
            duration_days=4,
            duration_nights=3,
            adult_price=250000,
            status=Package.Status.PUBLISHED,
        )
        self.package.collections.add(self.collection)
        Package.objects.create(
            name="Draft journey",
            slug="draft-journey",
            description="Not public.",
            main_destination=self.mara,
            duration_days=2,
            duration_nights=1,
            adult_price=1000,
            status=Package.Status.DRAFT,
        )

    def test_catalogue_routes_render_published_content(self):
        for name, kwargs, expected in (
            ("packages", {}, "Mara Discovery"),
            ("tours_safaris", {}, "Mara Discovery"),
            ("international_trips", {}, "International trips"),
            ("destinations", {}, "Kenya"),
            ("destination_detail", {"slug": "maasai-mara"}, "Mara Discovery"),
            ("package_detail", {"slug": "mara-discovery"}, "Mara Discovery"),
            ("package_gallery", {"slug": "mara-discovery"}, "Mara Discovery"),
            ("collection_detail", {"slug": "kenya-safaris"}, "Mara Discovery"),
        ):
            with self.subTest(name=name):
                response = self.client.get(reverse(name, kwargs=kwargs), HTTP_HOST="localhost")
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, expected)

    def test_draft_packages_are_not_public(self):
        response = self.client.get(reverse("packages"), HTTP_HOST="localhost")
        self.assertContains(response, "Mara Discovery")
        self.assertNotContains(response, "Draft journey")

    def test_catalogue_filter_by_collection(self):
        response = self.client.get(reverse("packages") + "?collection=kenya-safaris", HTTP_HOST="localhost")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mara Discovery")
