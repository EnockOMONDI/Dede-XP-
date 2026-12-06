import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from travel.models import Destination, Package, PackageCategory, TravelCollection


class Command(BaseCommand):
    help = "Validate or apply an approved Dede catalogue JSON export. Dry-run is the default."

    def add_arguments(self, parser):
        parser.add_argument("path", type=Path, help="Path to the approved catalogue JSON file")
        parser.add_argument("--apply", action="store_true", help="Write the approved records; omit for validation only")

    def handle(self, *args, **options):
        path = options["path"]
        if not path.is_file():
            raise CommandError(f"Catalogue file does not exist: {path}")
        try:
            payload = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            raise CommandError(f"Invalid JSON: {exc}") from exc
        if not isinstance(payload, dict):
            raise CommandError("The catalogue root must be a JSON object.")

        destinations = payload.get("destinations", [])
        categories = payload.get("categories", [])
        collections = payload.get("collections", [])
        packages = payload.get("packages", [])
        self._validate_unique(destinations, "destinations")
        self._validate_unique(categories, "categories")
        self._validate_unique(collections, "collections")
        self._validate_unique(packages, "packages")
        self.stdout.write(self.style.SUCCESS(f"Validated {len(destinations)} destinations, {len(categories)} categories, {len(collections)} collections, and {len(packages)} packages."))
        if not options["apply"]:
            self.stdout.write("Dry run only. Re-run with --apply after content and relationships are approved.")
            return

        with transaction.atomic():
            destination_map = {}
            for item in destinations:
                obj, _ = Destination.objects.update_or_create(slug=item["slug"], defaults={key: value for key, value in item.items() if key != "slug"})
                destination_map[item["slug"]] = obj
            for item in categories:
                PackageCategory.objects.update_or_create(slug=item["slug"], defaults={key: value for key, value in item.items() if key != "slug"})
            for item in collections:
                TravelCollection.objects.update_or_create(slug=item["slug"], defaults={key: value for key, value in item.items() if key != "slug"})
            category_map = {item.slug: item for item in PackageCategory.objects.filter(slug__in=[row["slug"] for row in categories])}
            collection_map = {item.slug: item for item in TravelCollection.objects.filter(slug__in=[row["slug"] for row in collections])}
            for item in packages:
                data = dict(item)
                destination = destination_map.get(data.pop("destination_slug"))
                category = category_map.get(data.pop("category_slug", ""))
                collection_slugs = data.pop("collection_slugs", [])
                if not destination:
                    raise CommandError(f"Package {item.get('slug')} references an unknown destination.")
                data["main_destination"] = destination
                data["category"] = category
                package, _ = Package.objects.update_or_create(slug=data.pop("slug"), defaults=data)
                package.collections.set([collection_map[slug] for slug in collection_slugs if slug in collection_map])
        self.stdout.write(self.style.SUCCESS("Approved catalogue applied."))

    def _validate_unique(self, rows, label):
        slugs = [row.get("slug") for row in rows]
        if any(not slug for slug in slugs):
            raise CommandError(f"Every {label} record requires a slug.")
        if len(slugs) != len(set(slugs)):
            raise CommandError(f"Duplicate slug found in {label}.")
