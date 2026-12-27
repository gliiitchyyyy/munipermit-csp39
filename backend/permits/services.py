from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import (
    Application, AuditEntry, DepartmentReview, InformationRequest,
    Notification, Permit, PermitCounter, Profile, Receipt, ReviewInterval,
)

ZONE_LIMITS = {"A": 4, "B": 3, "C": 2}
APPROVING_DECISIONS = {DepartmentReview.Decision.APPROVED, DepartmentReview.Decision.CONDITIONAL}


def fee_for(area):
    amount = Decimal(str(area)) * Decimal("0.5")
    return max(Decimal("50"), amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def zone_allowed(zone, floors):
    return zone in ZONE_LIMITS and isinstance(floors, int) and 1 <= floors <= ZONE_LIMITS[zone]


def active_duration_days(intervals, now):
    seconds = sum(
        max(0, ((end or now) - start).total_seconds())
        for start, end in intervals
    )
    return int(seconds // 86400)


def active_review_days(app, now=None):
    now = now or timezone.now()
    intervals = app.review_intervals.values_list("started_at", "ended_at")
    return active_duration_days(intervals, now)


def profile(user):
    if not user.is_authenticated:
        raise PermissionDenied("Authentication required.")
    return Profile.objects.get_or_create(user=user)[0]


def require_role(user, *roles):
    if profile(user).role not in roles:
        raise PermissionDenied("Role cannot perform this action.")


def audit(actor, application, action, **details):
    return AuditEntry.objects.create(actor=actor, application=application, action=action, details=details)


def _close_clock(app, now):
    ReviewInterval.objects.filter(application=app, ended_at__isnull=True).update(ended_at=now)


def record_receipt(app, user, reference, now=None):
    now = now or timezone.now()
    if app.applicant_id != user.pk:
        raise PermissionDenied("Not your application.")
    if app.status != Application.State.SUBMITTED:
        raise ValidationError("Receipt can only be submitted before review.")
    if not reference or len(reference) > 120:
        raise ValidationError("Receipt reference is required (max 120 characters).")
    receipt, _ = Receipt.objects.update_or_create(application=app, defaults={
        "reference": reference, "verified": False, "verified_by": None, "verified_at": None
    })
    audit(user, app, "receipt_recorded")
    return receipt


@transaction.atomic
def verify_receipt(app, clerk, now=None):
    require_role(clerk, Profile.Role.CLERK, Profile.Role.ADMIN)
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=app.pk)
    if app.status != Application.State.SUBMITTED:
        raise ValidationError("Application must be submitted.")
    receipt = Receipt.objects.select_for_update().filter(application=app).first()
    if not receipt:
        raise ValidationError("No receipt has been provided.")
    receipt.verified = True
    receipt.verified_by = clerk
    receipt.verified_at = now
    receipt.save(update_fields=["verified", "verified_by", "verified_at"])
    audit(clerk, app, "receipt_verified")
    return receipt


@transaction.atomic
def start_review(app, clerk, now=None):
    require_role(clerk, Profile.Role.CLERK, Profile.Role.ADMIN)
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=app.pk)
    if app.status != Application.State.SUBMITTED:
        raise ValidationError("Application is not awaiting completeness review.")
    if InformationRequest.objects.filter(review__application=app, replied_at__isnull=True).exists():
        raise ValidationError("An information request remains open.")
    if not all(bool(getattr(app, key)) for key in ("site_plan", "structural_drawing", "ownership_deed")):
        raise ValidationError("All three documents are required.")
    if not Receipt.objects.filter(application=app, verified=True).exists():
        raise ValidationError("Verified receipt required before completeness check.")
    if not zone_allowed(app.zone, app.floors):
        raise ValidationError("Floors exceed zone limit.")
    if app.fee != fee_for(app.area):
        raise ValidationError("Application fee is inconsistent.")
    for department in ("zoning", "structural", "fire"):
        DepartmentReview.objects.get_or_create(application=app, department=department)
    if not ReviewInterval.objects.filter(application=app, ended_at__isnull=True).exists():
        ReviewInterval.objects.create(application=app, started_at=now)
    app.status = Application.State.IN_REVIEW
    app.save(update_fields=["status"])
    audit(clerk, app, "completeness_passed")
    return app


@transaction.atomic
def decide_review(review, reviewer, decision, notes="", now=None):
    require_role(reviewer, Profile.Role.REVIEWER)
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=review.application_id)
    review = DepartmentReview.objects.select_for_update().get(pk=review.pk)
    if review.department != profile(reviewer).department:
        raise PermissionDenied("Reviewer belongs to another department.")
    if app.applicant_id == reviewer.pk:
        raise PermissionDenied("Cannot review own application.")
    if app.status != Application.State.IN_REVIEW or review.decision != DepartmentReview.Decision.PENDING:
        raise ValidationError("Review is not pending.")
    if decision not in APPROVING_DECISIONS | {DepartmentReview.Decision.REJECTED}:
        raise ValidationError("Invalid decision.")
    if decision != DepartmentReview.Decision.APPROVED and not notes.strip():
        raise ValidationError("Notes required for rejection or conditions.")
    review.decision, review.notes, review.reviewer, review.decided_at = decision, notes.strip(), reviewer, now
    review.save(update_fields=["decision", "notes", "reviewer", "decided_at"])
    audit(reviewer, app, "review_decision", department=review.department, decision=decision)
    if decision == DepartmentReview.Decision.REJECTED:
        _close_clock(app, now)
        app.status = Application.State.REJECTED
        app.save(update_fields=["status"])
        Notification.objects.get_or_create(user=app.applicant, application=app, category="rejected",
                                           defaults={"message": "Application rejected by " + review.department})
    return review


@transaction.atomic
def request_information(review, reviewer, question, now=None):
    require_role(reviewer, Profile.Role.REVIEWER)
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=review.application_id)
    review = DepartmentReview.objects.select_for_update().get(pk=review.pk)
    if review.department != profile(reviewer).department:
        raise PermissionDenied("Wrong department.")
    if app.applicant_id == reviewer.pk:
        raise PermissionDenied("Cannot review own application.")
    if app.status != Application.State.IN_REVIEW or review.decision != DepartmentReview.Decision.PENDING:
        raise ValidationError("Information can only be requested during a pending review.")
    if not question.strip():
        raise ValidationError("Question required.")
    req = InformationRequest.objects.create(review=review, question=question.strip(),
                                           requested_at=now, due_at=now + timedelta(days=60))
    _close_clock(app, now)
    app.status = Application.State.INFO_REQUESTED
    app.save(update_fields=["status"])
    Notification.objects.get_or_create(user=app.applicant, application=app,
                                       category="info_" + str(req.pk),
                                       defaults={"message": "More information needed: " + question[:200]})
    audit(reviewer, app, "information_requested", request_id=req.pk)
    return req


@transaction.atomic
def reply_information(info, applicant, response, now=None):
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=info.review.application_id)
    info = InformationRequest.objects.select_for_update().get(pk=info.pk)
    if app.applicant_id != applicant.pk:
        raise PermissionDenied("Not your application.")
    if app.status != Application.State.INFO_REQUESTED or info.replied_at:
        raise ValidationError("Information request is not open.")
    if now > info.due_at:
        raise ValidationError("Reply deadline has passed.")
    if not response.strip():
        raise ValidationError("Response is required.")
    info.response, info.replied_at = response.strip(), now
    info.save(update_fields=["response", "replied_at"])
    if not InformationRequest.objects.filter(review__application=app, replied_at__isnull=True).exists():
        app.status = Application.State.SUBMITTED
        app.save(update_fields=["status"])
    audit(applicant, app, "information_replied", request_id=info.pk)
    return info


@transaction.atomic
def issue_permit(app, director, now=None):
    require_role(director, Profile.Role.DIRECTOR)
    now = now or timezone.now()
    app = Application.objects.select_for_update().get(pk=app.pk)
    reviews = list(DepartmentReview.objects.select_for_update().filter(application=app))
    if app.status != Application.State.IN_REVIEW:
        raise ValidationError("Application is not in review.")
    if len(reviews) != 3 or {r.department for r in reviews} != {"zoning", "structural", "fire"}:
        raise ValidationError("Three independent departmental reviews are required.")
    if any(r.decision not in APPROVING_DECISIONS for r in reviews):
        raise ValidationError("All three departments must approve before issuance.")
    if Permit.objects.filter(application=app).exists():
        raise ValidationError("Permit already issued.")
    counter, _ = PermitCounter.objects.select_for_update().get_or_create(year=now.year, defaults={"next_value": 1})
    number = "BP-" + str(now.year) + "-" + str(counter.next_value).zfill(4)
    counter.next_value += 1
    counter.save(update_fields=["next_value"])
    conditions = "\n".join(r.department + ": " + r.notes for r in reviews
                            if r.decision == DepartmentReview.Decision.CONDITIONAL)
    permit = Permit.objects.create(application=app, number=number, issued_at=now,
                                   expires_at=now + relativedelta(years=1), conditions=conditions)
    _close_clock(app, now)
    app.status = Application.State.APPROVED
    app.save(update_fields=["status"])
    audit(director, app, "permit_issued", permit_number=number)
    Notification.objects.get_or_create(user=app.applicant, application=app, category="issued",
                                       defaults={"message": "Permit issued: " + number})
    return permit


@transaction.atomic
def extend_permit(permit, user, now=None):
    now = now or timezone.now()
    permit = Permit.objects.select_for_update().select_related("application").get(pk=permit.pk)
    if permit.application.applicant_id != user.pk and profile(user).role not in (Profile.Role.CLERK, Profile.Role.ADMIN):
        raise PermissionDenied("Not authorized to extend permit.")
    if permit.application.status != Application.State.APPROVED or permit.extended or permit.started_at or now >= permit.expires_at:
        raise ValidationError("Permit must be valid, unstarted and not previously extended.")
    permit.expires_at = permit.expires_at + relativedelta(months=6)
    permit.extended = True
    permit.save(update_fields=["expires_at", "extended"])
    audit(user, permit.application, "permit_extended")
    return permit


@transaction.atomic
def start_construction(permit, applicant, now=None):
    now = now or timezone.now()
    permit = Permit.objects.select_for_update().select_related("application").get(pk=permit.pk)
    if permit.application.applicant_id != applicant.pk:
        raise PermissionDenied("Only permit holder can report construction start.")
    if permit.application.status != Application.State.APPROVED or permit.started_at or now >= permit.expires_at:
        raise ValidationError("Permit is not valid for construction start.")
    permit.started_at = now
    permit.save(update_fields=["started_at"])
    permit.application.status = Application.State.STARTED
    permit.application.save(update_fields=["status"])
    audit(applicant, permit.application, "construction_started")
    return permit


@transaction.atomic
def maintenance(now=None):
    now = now or timezone.now()
    counts = {"day25": 0, "day30": 0, "lapsed": 0, "expired": 0}
    User = get_user_model()
    for app in Application.objects.select_for_update().filter(status=Application.State.IN_REVIEW):
        days = active_review_days(app, now)
        for threshold, action, role in ((25, "reminder_day25", Profile.Role.REVIEWER),
                                        (30, "escalation_day30", Profile.Role.DIRECTOR)):
            if days >= threshold and not AuditEntry.objects.filter(application=app, action=action).exists():
                if role == Profile.Role.REVIEWER:
                    departments = set(app.reviews.filter(decision="pending").values_list("department", flat=True))
                    recipients = User.objects.filter(permit_profile__role=role,
                                                     permit_profile__department__in=departments)
                else:
                    recipients = User.objects.filter(permit_profile__role=role)
                for user in recipients:
                    Notification.objects.get_or_create(user=user, application=app, category=action,
                                                       defaults={"message": "Application #" + str(app.pk) + " reached active review day " + str(threshold)})
                audit(None, app, action, active_days=days)
                counts["day25" if threshold == 25 else "day30"] += 1
    for app in Application.objects.select_for_update().filter(status=Application.State.INFO_REQUESTED):
        if InformationRequest.objects.filter(review__application=app, replied_at__isnull=True, due_at__lte=now).exists():
            app.status = Application.State.LAPSED
            app.save(update_fields=["status"])
            audit(None, app, "application_lapsed")
            counts["lapsed"] += 1
    for permit in Permit.objects.select_for_update().select_related("application").filter(
            application__status=Application.State.APPROVED, started_at__isnull=True, expires_at__lte=now):
        permit.application.status = Application.State.EXPIRED
        permit.application.save(update_fields=["status"])
        audit(None, permit.application, "permit_expired")
        counts["expired"] += 1
    return counts
