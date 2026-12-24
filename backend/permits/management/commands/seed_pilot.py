"""Reproducible *fictional* pilot-scale data, never a live municipal integration."""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from permits.models import (
    Application, DepartmentReview, InformationRequest, Profile,
    Receipt, ReviewInterval,
)
from permits.services import fee_for, issue_permit


class Command(BaseCommand):
    help = "Seed fictional 500-case, 12-reviewer pilot-scale dataset (DEBUG only)."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=500)

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Synthetic pilot seeding is disabled outside DEBUG mode.")
        count = int(options["count"])
        if not 1 <= count <= 1000:
            raise CommandError("Count must be 1 through 1000.")
        if Application.objects.filter(address__startswith="Fictional Pilot Plot").exists():
            raise CommandError("Pilot dataset is already seeded; no duplicates created.")

        User = get_user_model()

        def synthetic_user(username, role, department=""):
            user, new = User.objects.get_or_create(username=username, defaults={
                "email": username + "@example.invalid",
            })
            if new:
                user.set_unusable_password()
                user.save(update_fields=["password"])
            Profile.objects.update_or_create(user=user, defaults={
                "role": role, "department": department, "email_verified": True,
            })
            return user

        director = synthetic_user("pilot_director", Profile.Role.DIRECTOR)
        owners = [synthetic_user(f"pilot_owner_{i:02d}", Profile.Role.APPLICANT) for i in range(1, 41)]
        for department in ("zoning", "structural", "fire"):
            for i in range(1, 5):
                synthetic_user(f"pilot_{department}_{i}", Profile.Role.REVIEWER, department)

        now = timezone.now()
        states = ("submitted", "in_review", "info_requested", "rejected", "lapsed", "approved")
        for i in range(count):
            state = states[i % len(states)]
            zone = ("A", "B", "C")[i % 3]
            floors = {"A": 4, "B": 3, "C": 2}[zone]
            area = Decimal(60 + (i % 20) * 10)
            app = Application.objects.create(
                applicant=owners[i % len(owners)],
                address=f"Fictional Pilot Plot {i+1:04d}",
                zone=zone, floors=floors, area=area, fee=fee_for(area),
                site_plan=f"private/site/pilot_{i+1}.pdf",
                structural_drawing=f"private/structural/pilot_{i+1}.pdf",
                ownership_deed=f"private/deed/pilot_{i+1}.pdf",
            )
            if state == "submitted":
                continue
            Receipt.objects.create(application=app, reference=f"FICTIONAL-{i+1:05d}",
                                   verified=True, verified_by=director, verified_at=now)
            reviews = {dep: DepartmentReview.objects.create(application=app, department=dep)
                       for dep in ("zoning", "structural", "fire")}
            start = now - timedelta(days=1 + (i % 29))
            interval = ReviewInterval.objects.create(application=app, started_at=start)
            app.status = Application.State.IN_REVIEW
            app.save(update_fields=["status"])
            if state == "in_review":
                continue
            if state == "approved":
                for review in reviews.values():
                    review.decision = DepartmentReview.Decision.APPROVED
                    review.decided_at = now
                    review.save(update_fields=["decision", "decided_at"])
                issue_permit(app, director, now=now)
                continue
            interval.ended_at = now - timedelta(days=1)
            interval.save(update_fields=["ended_at"])
            if state == "rejected":
                reviews["fire"].decision = DepartmentReview.Decision.REJECTED
                reviews["fire"].notes = "Synthetic objection"
                reviews["fire"].save(update_fields=["decision", "notes"])
                app.status = Application.State.REJECTED
            else:
                when = now - timedelta(days=75 if state == "lapsed" else 15)
                InformationRequest.objects.create(
                    review=reviews["zoning"], question="Synthetic missing clarification",
                    requested_at=when, due_at=when + timedelta(days=60),
                )
                app.status = (Application.State.LAPSED if state == "lapsed"
                              else Application.State.INFO_REQUESTED)
            app.save(update_fields=["status"])
        total = Application.objects.filter(address__startswith="Fictional Pilot Plot").count()
        self.stdout.write(self.style.SUCCESS(
            f"Created {total} fictional applications and 12 fictional reviewer accounts. "
            "Document paths are placeholders: do not use these records for a real pilot."
        ))
