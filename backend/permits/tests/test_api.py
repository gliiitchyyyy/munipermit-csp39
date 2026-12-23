from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
from permits.models import Application, Profile

pytestmark = pytest.mark.django_db


def actor(username, role, dept=""):
    user = get_user_model().objects.create_user(username=username, password="VeryStrongPass!123",
                                                email=username + "@example.com")
    Profile.objects.create(user=user, role=role, department=dept, email_verified=True)
    return user


def test_anonymous_application_access_denied():
    assert APIClient().get("/api/applications").status_code == 401


def test_submit_requires_all_documents_and_floor_limit():
    user = actor("testuser1", "applicant")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION="Token " + Token.objects.create(user=user).key)
    invalid = client.post("/api/applications", {
        "address": "District 1", "zone": "B", "floors": 4, "area": "100",
    }, format="multipart")
    assert invalid.status_code == 400
    assert Application.objects.count() == 0
    doc = lambda name: SimpleUploadedFile(name, b"%PDF-test", content_type="application/pdf")
    valid = client.post("/api/applications", {
        "address": "District 1", "zone": "B", "floors": 3, "area": "100",
        "site_plan": doc("site.pdf"), "structural_drawing": doc("structure.pdf"),
        "ownership_deed": doc("deed.pdf"),
    }, format="multipart")
    assert valid.status_code == 201
    assert Application.objects.get().fee == Decimal("50.00")


def test_foreign_applicant_cannot_access_another_applicant():
    owner = actor("owner_access", "applicant")
    stranger = actor("stranger_access", "applicant")
    app = Application.objects.create(
        applicant=owner, address="Plot A", zone="A", floors=2, area=Decimal("80"),
        fee=Decimal("50"), site_plan="private/site/test.pdf",
        structural_drawing="private/structural/test.pdf",
        ownership_deed="private/deed/test.pdf")
    client = APIClient()
    client.force_authenticate(stranger)
    assert client.get("/api/applications/" + str(app.pk)).status_code == 404


def test_public_register_is_anonymous():
    response = APIClient().get("/api/public/permits")
    assert response.status_code == 200
    assert response.json() == []


def test_public_register_has_constant_query_count(django_assert_num_queries):
    from django.utils import timezone
    from permits.models import DepartmentReview, Permit, Receipt, ReviewInterval
    from permits.services import issue_permit
    owner = actor("query_owner", "applicant")
    director = actor("query_director", "director")
    for n in range(7):
        app = Application.objects.create(
            applicant=owner, address=f"Synthetic {n}", zone="A", floors=2,
            area=Decimal("80"), fee=Decimal("50"),
            site_plan="private/site/test.pdf", structural_drawing="private/structural/test.pdf",
            ownership_deed="private/deed/test.pdf", status=Application.State.IN_REVIEW,
        )
        for department in ("zoning", "structural", "fire"):
            DepartmentReview.objects.create(application=app, department=department, decision="approved")
        Receipt.objects.create(application=app, reference=f"S-{n}", verified=True)
        ReviewInterval.objects.create(application=app, started_at=timezone.now())
        issue_permit(app, director)
    with django_assert_num_queries(1):
        response = APIClient().get("/api/public/permits")
    assert response.status_code == 200
    assert len(response.data) == 7
