from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from permits.models import Profile

class Command(BaseCommand):
    help = "Create fictional demonstration users; only permitted in debug mode."

    def handle(self, *args, **options):
        from django.conf import settings
        if not settings.DEBUG:
            raise RuntimeError("Never seed demonstration credentials in production.")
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
            user, created = get_user_model().objects.get_or_create(username="demo_" + name,
                defaults={"email": "demo_" + name + "@example.invalid"})
            if created:
                user.set_password("DemoPass!2026")
                user.save()
            Profile.objects.update_or_create(user=user, defaults={
                "role": role, "department": department, "email_verified": True})
        self.stdout.write("Demo users ready. Password for new demo users: DemoPass!2026")
