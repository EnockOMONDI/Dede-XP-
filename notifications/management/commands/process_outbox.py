from django.core.management.base import BaseCommand

from notifications.services import process_batch


class Command(BaseCommand):
    help = "Process pending transactional email outbox messages."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=25)

    def handle(self, *args, **options):
        result = process_batch(limit=max(1, min(options["limit"], 100)))
        self.stdout.write(self.style.SUCCESS(str(result)))
