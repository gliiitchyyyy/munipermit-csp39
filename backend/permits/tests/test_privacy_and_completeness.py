from decimal import Decimal
from pathlib import Path
import pytest
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.db import IntegrityError, connection, transaction
from rest_framework.test import APIClient

from permits.models import Application, DepartmentReview, Notification, Permit, Profile, Receipt
from permits.services import start_review
from .test_api import actor

pytestmark = pytest.mark.django_db


def example_application(owner):
    app = Application.objects.create(
        applicant=owner, address="Test plot 15", zone="A", floors=2,
        area=Decimal("200.00"), fee=Decimal("100.00"),
        site_plan="private/site/plan.pdf", structural_drawing="private/structural/drawing.pdf",
        ownership_deed="private/deed/deed.pdf",
    )
    return app


def test_owner_downloads_protected_document_but_stranger_does_not(tmp_path, settings):
    settings.MEDIA_ROOT = str(tmp_path)
    owner = actor("doc_owner", "applicant")
    stranger = actor("doc_stranger", "applicant")
    app = example_application(owner)
    file_path = Path(settings.MEDIA_ROOT) / app.site_plan.name
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(b"%PDF-document")
    client = APIClient()
    assert client.get(f"/api/applications/{app.pk}/documents/site_plan").status_code == 401
    client.force_authenticate(stranger)
    assert client.get(f"/api/applications/{app.pk}/documents/site_plan").status_code in (403, 404)
    client.force_authenticate(owner)
    reply = client.get(f"/api/applications/{app.pk}/documents/site_plan")
    assert reply.status_code == 200
    assert b"".join(reply.streaming_content) == b"%PDF-document"


def test_staff_document_access_respects_department(tmp_path, settings):
    settings.MEDIA_ROOT = str(tmp_path)
    owner = actor("doc_applicant", "applicant")
    other = actor("doc_other", "applicant")
    reviewer = actor("doc_review_z", "reviewer", "zoning")
    app = example_application(owner)
    app2 = example_application(other)
    DepartmentReview.objects.create(application=app, department="zoning")
    Path(settings.MEDIA_ROOT, "private/site").mkdir(parents=True, exist_ok=True)
    Path(settings.MEDIA_ROOT, app.site_plan.name).write_bytes(b"%PDF-document")
    client = APIClient()
    client.force_authenticate(reviewer)
    assert client.get(f"/api/applications/{app.pk}/documents/site_plan").status_code == 200
    assert client.get(f"/api/applications/{app2.pk}/documents/site_plan").status_code in (403, 404)


def test_reviewer_can_only_read_their_department_decision():
    owner = actor("owned_review", "applicant")
    reviewer = actor("zoning_reviewer", "reviewer", "zoning")
    app = example_application(owner)
    DepartmentReview.objects.create(application=app, department="zoning", decision="approved")
    DepartmentReview.objects.create(application=app, department="fire", decision="rejected", notes="Private notes")
    client = APIClient()
    client.force_authenticate(reviewer)
    response = client.get(f"/api/applications/{app.pk}")
    assert response.status_code == 200
    assert len(response.data["reviews"]) == 1
    assert response.data["reviews"][0]["department"] == "zoning"
    assert "Private notes" not in str(response.data)


def test_incomplete_application_notifies_applicant_with_reason():
    owner = actor("missing_document_owner", "applicant")
    clerk = actor("complete_clerk", "clerk")
    app = example_application(owner)
    client = APIClient()
    client.force_authenticate(clerk)
    response = client.post(f"/api/applications/{app.pk}/completeness",
                           {"complete": False, "notes": "Site plan is unreadable"}, format="json")
    assert response.status_code == 200
    assert Notification.objects.filter(user=owner, application=app,
                                        message__icontains="unreadable").exists()


@pytest.mark.django_db(transaction=True)
def test_database_rejects_direct_permit_without_three_approvals():
    if connection.vendor != "postgresql":
        pytest.skip("Database trigger enforced on PostgreSQL deployment.")
    owner = actor("direct_owner", "applicant")
    app = example_application(owner)
    from django.utils import timezone
    now = timezone.now()
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Permit.objects.create(application=app, number="BP-2026-0001",
                                  issued_at=now, expires_at=now)
