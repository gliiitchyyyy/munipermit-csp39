import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from permits.models import Profile


class Command(BaseCommand):
    help = "Create fictional development or opt-in staging demonstration accounts."

    def handle(self, *args, **options):
        demo_enabled = os.getenv("MUNIPERMIT_DEMO_MODE") == "1"
        private_password = os.getenv("MUNIPERMIT_DEMO_PASSWORD", "")
        if not settings.DEBUG and not (demo_enabled and len(private_password) >= 12):
            raise RuntimeError(
                "Staging demo accounts require MUNIPERMIT_DEMO_MODE=1 and a private "
                "MUNIPERMIT_DEMO_PASSWORD of at least 12 characters."
            )
        password = "DemoPass!2026" if settings.DEBUG else private_password
        users = [
            ("clerk", "clerk", ""),
            ("zoning", "reviewer", "zoning"),
            ("structural", "reviewer", "structural"),
            ("fire", "reviewer", "fire"),
            ("director", "director", ""),
            ("admin", "admin", ""),
            ("applicant", "applicant", ""),
        ]
        for name, role, department in users:
            username = "demo_" + name
            user, created = get_user_model().objects.get_or_create(
                username=username, defaults={"email": username + "@example.invalid"}
            )
            if not created and user.email != username + "@example.invalid":
                raise RuntimeError("Conflicting non-demo account: " + username)
            if created:
                user.set_password(password)
                user.save()
            Profile.objects.update_or_create(user=user, defaults={
                "role": role, "department": department, "email_verified": True
            })
        if settings.DEBUG:
            self.stdout.write("Fictional local demo accounts ready.")
        else:
            self.stdout.write("Private staging demo accounts provisioned. Credentials not logged.")
