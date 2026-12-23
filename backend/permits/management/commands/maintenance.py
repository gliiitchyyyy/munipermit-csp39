from django.core.management.base import BaseCommand
from permits.services import maintenance

class Command(BaseCommand):
    help = "Process active review deadlines, information lapses and permit expirations."

    def handle(self, *args, **options):
        self.stdout.write(str(maintenance()))
