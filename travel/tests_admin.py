import json
import tempfile

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Destination, Package


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class CatalogueAdminTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser(username="catalogue", email="catalogue@example.com", password="test-password")
        self.client.force_login(user)

    def test_package_admin_is_reachable_for_staff(self):
        response = self.client.get(reverse("admin:travel_package_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Packages")
        response = self.client.get(reverse("admin:travel_package_add"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Featured media")

    def test_catalogue_import_defaults_to_dry_run(self):
        with tempfile.NamedTemporaryFile(mode="w+", suffix=".json") as file:
            json.dump({"destinations": [{"slug": "kenya", "name": "Kenya"}]}, file)
            file.flush()
            call_command("import_catalogue", file.name)
        self.assertFalse(Destination.objects.filter(slug="kenya").exists())
        self.assertFalse(Package.objects.exists())
