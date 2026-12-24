from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.exceptions import PermissionDenied, ValidationError

from permits.models import (
    Application, AuditEntry, DepartmentReview, InformationRequest,
    Permit, Profile, Receipt,
)
from permits.services import (
    active_review_days, decide_review, extend_permit, issue_permit,
    maintenance, reply_information, request_information, start_construction,
    start_review, verify_receipt,
)

pytestmark = pytest.mark.django_db
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def person(name, role, department=""):
    user = get_user_model().objects.create_user(username=name, email=name + "@example.org", password="SecurePass!123")
    Profile.objects.create(user=user, role=role, department=department, email_verified=True)
    return user


def submission(owner):
    return Application.objects.create(
        applicant=owner, address="Plot 17, District A", zone="B", floors=3,
        area=Decimal("200.00"), fee=Decimal("100.00"),
        site_plan=SimpleUploadedFile("site.pdf", b"%PDF-test"),
        structural_drawing=SimpleUploadedFile("structure.pdf", b"%PDF-test"),
        ownership_deed=SimpleUploadedFile("deed.pdf", b"%PDF-test"),
    )


def approved_reviews(app):
    for dept in ("zoning", "structural", "fire"):
        review = app.reviews.get(department=dept)
        decide_review(review, person("review_" + dept, "reviewer", dept), "approved", now=T0 + timedelta(days=1))


def test_clerk_cannot_start_without_verified_receipt():
    owner, clerk = person("owner1", "applicant"), person("clerk1", "clerk")
    app = submission(owner)
    with pytest.raises(ValidationError):
        start_review(app, clerk, now=T0)
    assert app.reviews.count() == 0
    Receipt.objects.create(application=app, reference="bank-123")
    verify_receipt(app, clerk, now=T0)
    start_review(app, clerk, now=T0)
    assert set(app.reviews.values_list("department", flat=True)) == {"zoning", "structural", "fire"}
    with pytest.raises(ValidationError):
        start_review(app, clerk, now=T0)


def test_issue_blocked_until_three_approvals():
    owner, clerk, director = person("owner2", "applicant"), person("clerk2", "clerk"), person("dir2", "director")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    with pytest.raises(ValidationError):
        issue_permit(app, director, now=T0 + timedelta(days=1))
    approved_reviews(app)
    permit = issue_permit(app, director, now=T0 + timedelta(days=2))
    assert permit.number == "BP-2026-0001"
    assert app.reviews.count() == 3
    assert Permit.objects.count() == 1


def test_rejection_prevents_issuance():
    owner, clerk = person("owner3", "applicant"), person("clerk3", "clerk")
    director = person("dir3", "director")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    decide_review(app.reviews.get(department="zoning"), person("reviewer3", "reviewer", "zoning"),
                  "rejected", notes="Unsafe floors", now=T0 + timedelta(days=1))
    app.refresh_from_db()
    assert app.status == Application.State.REJECTED
    with pytest.raises(ValidationError):
        issue_permit(app, director, now=T0 + timedelta(days=1))


def test_info_request_pauses_and_reply_resumes_without_reset():
    owner, clerk = person("owner4", "applicant"), person("clerk4", "clerk")
    reviewer = person("reviewer4", "reviewer", "fire")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    request = request_information(app.reviews.get(department="fire"), reviewer,
                                  "Clarify fire exit", now=T0 + timedelta(days=12))
    assert active_review_days(app, T0 + timedelta(days=17)) == 12
    reply_information(request, owner, "Attached clarification", now=T0 + timedelta(days=17))
    app.refresh_from_db()
    assert app.status == Application.State.SUBMITTED
    start_review(app, clerk, now=T0 + timedelta(days=17))
    assert active_review_days(app, T0 + timedelta(days=30)) == 25
    assert app.reviews.count() == 3
    maintenance(T0 + timedelta(days=30))
    assert AuditEntry.objects.filter(application=app, action="reminder_day25").count() == 1


def test_unauthorized_department_cannot_decide():
    owner, clerk = person("owner5", "applicant"), person("clerk5", "clerk")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    with pytest.raises(PermissionDenied):
        decide_review(app.reviews.get(department="zoning"),
                      person("wrong_dept", "reviewer", "fire"), "approved", now=T0)


def test_lapse_after_sixty_days_without_reply():
    owner, clerk = person("owner6", "applicant"), person("clerk6", "clerk")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    request_information(app.reviews.get(department="fire"),
                        person("reviewer6", "reviewer", "fire"), "Missing note", now=T0)
    maintenance(T0 + timedelta(days=60))
    app.refresh_from_db()
    assert app.status == Application.State.LAPSED


def test_extension_only_once_and_expiry_when_unstarted():
    owner, clerk = person("owner7", "applicant"), person("clerk7", "clerk")
    director = person("dir7", "director")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    approved_reviews(app)
    permit = issue_permit(app, director, now=T0 + timedelta(days=2))
    extend_permit(permit, owner, now=T0 + timedelta(days=3))
    with pytest.raises(ValidationError):
        extend_permit(permit, owner, now=T0 + timedelta(days=4))
    maintenance(T0 + timedelta(days=550))
    app.refresh_from_db()
    assert app.status == Application.State.EXPIRED


def test_started_permit_does_not_expire():
    owner, clerk = person("owner8", "applicant"), person("clerk8", "clerk")
    director = person("dir8", "director")
    app = submission(owner)
    Receipt.objects.create(application=app, reference="R", verified=True)
    start_review(app, clerk, now=T0)
    approved_reviews(app)
    permit = issue_permit(app, director, now=T0 + timedelta(days=2))
    start_construction(permit, owner, now=T0 + timedelta(days=3))
    maintenance(T0 + timedelta(days=700))
    app.refresh_from_db()
    assert app.status == Application.State.STARTED
