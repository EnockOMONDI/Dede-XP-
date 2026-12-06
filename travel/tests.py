from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import (
    Destination,
    Itinerary,
    ItineraryDay,
    MediaAsset,
    Package,
    PackageCategory,
    PackageDeparture,
    TravelCollection,
)


class CatalogueModelTests(TestCase):
    def setUp(self):
        self.country = Destination.objects.create(
            name="Kenya",
            slug="kenya",
            destination_type=Destination.Type.COUNTRY,
            region=Destination.Region.AFRICA,
        )
        self.mara = Destination.objects.create(
            name="Maasai Mara",
            slug="maasai-mara",
            destination_type=Destination.Type.PLACE,
            region=Destination.Region.AFRICA,
            parent=self.country,
        )
        self.category = PackageCategory.objects.create(name="Safaris", slug="safaris")
        self.collection = TravelCollection.objects.create(
            name="Kenya Safaris", slug="kenya-safaris", section=TravelCollection.Section.KENYA_SAFARI
        )

    def test_destination_hierarchy_and_package_relationships(self):
        package = Package.objects.create(
            name="Mara Discovery",
            slug="mara-discovery",
            description="A carefully planned Maasai Mara safari.",
            category=self.category,
            main_destination=self.mara,
            duration_days=4,
            duration_nights=3,
            adult_price=250000,
        )
        package.collections.add(self.collection)
        self.assertEqual(self.mara.parent, self.country)
        self.assertEqual(package.main_destination, self.mara)
        self.assertIn(package, self.collection.packages.all())
        self.assertEqual(package.slug, "mara-discovery")

    def test_published_package_requires_category_and_description(self):
        package = Package(
            name="Incomplete package",
            slug="incomplete-package",
            description="",
            main_destination=self.mara,
            duration_days=2,
            duration_nights=1,
            adult_price=1000,
            status=Package.Status.PUBLISHED,
        )
        with self.assertRaises(ValidationError) as error:
            package.full_clean()
        self.assertIn("category", error.exception.message_dict)
        self.assertIn("description", error.exception.message_dict)

    def test_departure_end_date_cannot_precede_start_date(self):
        package = Package.objects.create(
            name="Date test",
            slug="date-test",
            description="A valid description.",
            category=self.category,
            main_destination=self.mara,
            duration_days=2,
            duration_nights=1,
            adult_price=1000,
        )
        departure = PackageDeparture(
            package=package,
            label="Invalid dates",
            starts_on=date(2027, 1, 10),
            ends_on=date(2027, 1, 8),
        )
        with self.assertRaises(ValidationError):
            departure.full_clean()

    def test_itinerary_day_numbers_are_unique_per_itinerary(self):
        package = Package.objects.create(
            name="Itinerary test",
            slug="itinerary-test",
            description="A valid description.",
            category=self.category,
            main_destination=self.mara,
            duration_days=2,
            duration_nights=1,
            adult_price=1000,
        )
        itinerary = Itinerary.objects.create(package=package, title="Two-day itinerary")
        ItineraryDay.objects.create(itinerary=itinerary, day_number=1, title="Arrival")
        duplicate = ItineraryDay(itinerary=itinerary, day_number=1, title="Duplicate")
        with self.assertRaises(ValidationError):
            duplicate.validate_constraints()

    def test_media_asset_uses_provider_neutral_fallback_without_credentials(self):
        media = MediaAsset.objects.create(
            file_id="local-test-file",
            cdn_url="https://ucarecdn.com/local-test-file/",
            alt_text="Maasai Mara landscape",
        )
        self.assertEqual(media.public_url, "https://ucarecdn.com/local-test-file/")
        self.assertFalse(media.uploadcare_image)

    def test_catalogue_models_are_registered_in_unfold_admin(self):
        from django.contrib import admin

        for model_name in ("package", "destination", "travelcollection", "packagecategory", "itinerary", "serviceoffering", "experience"):
            self.assertIn(model_name, {model._meta.model_name for model in admin.site._registry})
