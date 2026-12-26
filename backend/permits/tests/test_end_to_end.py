import re

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APIClient

from permits.models import Application, DepartmentReview, Permit, Profile, Receipt
from .test_api import actor

pytestmark = pytest.mark.django_db


def test_full_api_journey_and_private_public_projection():
    applicant = actor("journey_applicant", "applicant")
    clerk = actor("journey_clerk", "clerk")
    reviewers = {
        dept: actor("journey_" + dept, "reviewer", dept)
        for dept in ("zoning", "structural", "fire")
    }
    director = actor("journey_director", "director")
    client = APIClient()
    client.force_authenticate(applicant)
    doc = lambda name: SimpleUploadedFile(name, b"%PDF-1.4 sample", content_type="application/pdf")
    submitted = client.post("/api/applications", {
        "address": "Fictional district", "zone": "B", "floors": 3, "area": "200",
        "site_plan": doc("site.pdf"), "structural_drawing": doc("draw.pdf"),
        "ownership_deed": doc("deed.pdf"),
    }, format="multipart")
    assert submitted.status_code == 201, submitted.data
    case_id = submitted.data["id"]
    assert submitted.data["fee"] == "100.00"
    assert submitted.data["receipt"] is None

    recorded = client.post(f"/api/applications/{case_id}/receipts", {"reference": "TEST-100"})
    assert recorded.status_code == 200
    pending = client.get(f"/api/applications/{case_id}")
    assert pending.data["receipt"] == {"reference": "TEST-100", "verified": False, "verified_at": None}
    client.force_authenticate(clerk)
    assert client.post(f"/api/applications/{case_id}/receipts/verify", {}).status_code == 200
    verified = client.get(f"/api/applications/{case_id}")
    assert verified.data["receipt"]["reference"] == "TEST-100"
    assert verified.data["receipt"]["verified"] is True
    opened = client.post(f"/api/applications/{case_id}/completeness", {"complete": True}, format="json")
    assert opened.status_code == 200, opened.data
    assert opened.data["reviews"] == 3

    client.force_authenticate(director)
    assert client.post(f"/api/applications/{case_id}/issue", {}).status_code == 400

    for dept, reviewer in reviewers.items():
        review = DepartmentReview.objects.get(application_id=case_id, department=dept)
        client.force_authenticate(reviewer)
        assert client.post(f"/api/reviews/{review.pk}/decision",
                           {"decision": "approved"}, format="json").status_code == 200

    client.force_authenticate(director)
    issued = client.post(f"/api/applications/{case_id}/issue", {}, format="json")
    assert issued.status_code == 201, issued.data
    assert issued.data["number"].startswith("BP-")
    client.force_authenticate(None)
    public = client.get("/api/public/permits")
    assert public.status_code == 200
    assert len(public.data) == 1
    assert public.data[0]["number"] == issued.data["number"]
    assert "applicant" not in str(public.data).lower()
    assert "ownership" not in str(public.data).lower()

    client.force_authenticate(applicant)
    details = client.get(f"/api/applications/{case_id}")
    permit_id = details.data["permit"]["id"]
    assert client.post(f"/api/permits/{permit_id}/extend", {}).status_code == 200
    assert client.post(f"/api/permits/{permit_id}/extend", {}).status_code == 400
    assert client.post(f"/api/permits/{permit_id}/construction-start", {}).status_code == 200
    assert Application.objects.get(pk=case_id).status == Application.State.STARTED


def test_demo_token_is_revoked_by_logout():
    user = actor("logout_applicant", "applicant")
    client = APIClient()
    login = client.post("/api/auth/login", {"username": user.username, "password": "VeryStrongPass!123"}, format="json")
    assert login.status_code == 200, login.data
    token = login.data["token"]
    client.credentials(HTTP_AUTHORIZATION="Token " + token)
    assert client.get("/api/auth/me").status_code == 200
    assert client.post("/api/auth/logout", {}, format="json").status_code == 200
    assert client.get("/api/auth/me").status_code == 401


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_register_verify_email_and_prevent_login_before_verification():
    client = APIClient()
    payload = {"username": "new_verified", "email": "new_verified@example.com", "password": "StrongApplicantPwd2026!"}
    registered = client.post("/api/auth/register", payload, format="json")
    assert registered.status_code == 201
    assert client.post("/api/auth/login", payload, format="json").status_code in (401, 403)
    assert len(mail.outbox) == 1
    found = re.search(r"token=([^\s]+)", mail.outbox[0].body)
    assert found
    verified = client.post("/api/auth/verify", {"token": found.group(1)}, format="json")
    assert verified.status_code == 200, verified.data
    assert client.post("/api/auth/login", payload, format="json").status_code == 200


def test_invalid_extension_blocked_at_api_boundary():
    user = actor("bad_extension", "applicant")
    client = APIClient()
    client.force_authenticate(user)
    fake = lambda name: SimpleUploadedFile(name, b"malicious", content_type="application/octet-stream")
    bad = client.post("/api/applications", {
        "address": "Demo", "zone": "A", "floors": 2, "area": "50",
        "site_plan": fake("site.exe"), "structural_drawing": fake("draw.exe"),
        "ownership_deed": fake("deed.exe"),
    }, format="multipart")
    assert bad.status_code == 400
    assert Application.objects.filter(applicant=user).count() == 0
