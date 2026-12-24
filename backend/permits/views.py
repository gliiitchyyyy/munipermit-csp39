from datetime import timedelta
from django.contrib.auth import authenticate, get_user_model
from django.db.models import Count
from django.http import FileResponse, Http404
from pathlib import Path
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from .models import Application, AuditEntry, DepartmentReview, InformationRequest, Notification, Permit, Profile
from .serializers import ApplicationSerializer, RegisterSerializer
from .services import (
    active_review_days, audit, decide_review, extend_permit, issue_permit, profile,
    record_receipt, reply_information, request_information, require_role,
    start_construction, start_review, verify_receipt,
)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    email = str(request.data.get("email", "")).strip().lower()
    username = str(request.data.get("username", "")).strip()
    password = str(request.data.get("password", ""))
    if not username or "@" not in email or len(password) < 10:
        raise ValidationError("Valid username, email, and password (10+ characters) required.")
    User = get_user_model()
    if User.objects.filter(username=username).exists() or User.objects.filter(email__iexact=email).exists():
        raise ValidationError("Username/email already registered.")
    user = User.objects.create_user(username=username, email=email, password=password, is_active=False)
    Profile.objects.create(user=user, role=Profile.Role.APPLICANT)
    from django.core.signing import TimestampSigner
    from django.core.mail import send_mail
    code = TimestampSigner(salt="applicant-email").sign(str(user.pk))
    from django.conf import settings
    link = settings.FRONTEND_URL + "/verify?token=" + code
    send_mail("Verify MuniPermit email", "Verify your email: " + link,
              settings.DEFAULT_FROM_EMAIL, [email])
    return Response({"message": "Check your email to verify your account."}, status=201)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def verify_email(request):
    from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
    try:
        user_id = TimestampSigner(salt="applicant-email").unsign(
            request.data.get("token", ""), max_age=24 * 3600)
    except (BadSignature, SignatureExpired):
        raise ValidationError("Invalid or expired verification token.")
    user = get_user_model().objects.get(pk=int(user_id))
    user.is_active = True
    user.save(update_fields=["is_active"])
    p = profile(user)
    p.email_verified = True
    p.save(update_fields=["email_verified"])
    return Response({"message": "Email verified."})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    user = authenticate(username=request.data.get("username", ""),
                        password=request.data.get("password", ""))
    if not user:
        raise PermissionDenied("Invalid credentials or unverified account.")
    token, _ = Token.objects.get_or_create(user=user)
    p = profile(user)
    return Response({"token": token.key, "username": user.username,
                     "role": p.role, "department": p.department})


@api_view(["POST"])
def logout(request):
    Token.objects.filter(user=request.user).delete()
    return Response({"message": "Signed out."})


@api_view(["GET"])
def me(request):
    p = profile(request.user)
    return Response({"username": request.user.username, "email": request.user.email,
                     "role": p.role, "department": p.department})


class ApplicationListCreate(generics.ListCreateAPIView):
    serializer_class = ApplicationSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        role = profile(self.request.user).role
        qs = Application.objects.all().order_by("-submitted_at")
        if role == Profile.Role.APPLICANT:
            return qs.filter(applicant=self.request.user)
        if role == Profile.Role.REVIEWER:
            return qs.filter(reviews__department=profile(self.request.user).department).distinct()
        return qs

    def perform_create(self, serializer):
        require_role(self.request.user, Profile.Role.APPLICANT)
        app = serializer.save()
        audit(self.request.user, app, "application_submitted")


class ApplicationDetail(generics.RetrieveAPIView):
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        role = profile(self.request.user).role
        qs = Application.objects.all()
        if role == Profile.Role.APPLICANT:
            return qs.filter(applicant=self.request.user)
        if role == Profile.Role.REVIEWER:
            return qs.filter(reviews__department=profile(self.request.user).department)
        return qs


def get_case(pk):
    try:
        return Application.objects.get(pk=pk)
    except Application.DoesNotExist:
        from django.http import Http404
        raise Http404


@api_view(["POST"])
def receipt(request, pk):
    app = get_case(pk)
    data = record_receipt(app, request.user, str(request.data.get("reference", "")))
    return Response({"reference": data.reference, "verified": data.verified})


@api_view(["POST"])
def receipt_verify(request, pk):
    data = verify_receipt(get_case(pk), request.user)
    return Response({"reference": data.reference, "verified": data.verified})


@api_view(["POST"])
def completeness(request, pk):
    app = get_case(pk)
    require_role(request.user, Profile.Role.CLERK, Profile.Role.ADMIN)
    if request.data.get("complete", True) in (False, "false", "False"):
        if app.status != Application.State.SUBMITTED:
            raise ValidationError("Application is not submitted.")
        note = str(request.data.get("notes", "")).strip()
        if not note:
            raise ValidationError("A reason is required.")
        audit(request.user, app, "completeness_returned", notes=note)
        Notification.objects.update_or_create(
            user=app.applicant, application=app, category="completeness_returned",
            defaults={"message": "Completeness check needs correction: " + note[:245]},
        )
        return Response({"status": "returned", "notes": note})
    app = start_review(app, request.user)
    return Response({"status": app.status, "reviews": app.reviews.count()})


@api_view(["POST"])
def review_decision(request, pk):
    try:
        review = DepartmentReview.objects.get(pk=pk)
    except DepartmentReview.DoesNotExist:
        from django.http import Http404
        raise Http404
    result = decide_review(review, request.user, str(request.data.get("decision", "")),
                           str(request.data.get("notes", "")))
    return Response({"decision": result.decision, "department": result.department})


@api_view(["POST"])
def information_request(request, pk):
    try:
        review = DepartmentReview.objects.get(pk=pk)
    except DepartmentReview.DoesNotExist:
        from django.http import Http404
        raise Http404
    req = request_information(review, request.user, str(request.data.get("question", "")))
    return Response({"id": req.pk, "due_at": req.due_at}, status=201)


@api_view(["GET"])
def my_info_requests(request, pk):
    app = get_case(pk)
    if app.applicant_id != request.user.pk:
        raise PermissionDenied("Not authorized.")
    return Response(list(InformationRequest.objects.filter(
        review__application=app).values("id", "question", "due_at", "replied_at", "response")))


@api_view(["POST"])
def information_reply(request, pk):
    try:
        info = InformationRequest.objects.select_related("review__application").get(pk=pk)
    except InformationRequest.DoesNotExist:
        from django.http import Http404
        raise Http404
    req = reply_information(info, request.user, str(request.data.get("response", "")))
    return Response({"id": req.pk, "replied_at": req.replied_at})


@api_view(["POST"])
def permit_issue(request, pk):
    permit = issue_permit(get_case(pk), request.user)
    return Response({"number": permit.number, "expires_at": permit.expires_at}, status=201)


@api_view(["POST"])
def permit_extend(request, pk):
    try:
        permit = Permit.objects.get(pk=pk)
    except Permit.DoesNotExist:
        from django.http import Http404
        raise Http404
    permit = extend_permit(permit, request.user)
    return Response({"expires_at": permit.expires_at, "extended": permit.extended})


@api_view(["POST"])
def construction_start(request, pk):
    try:
        permit = Permit.objects.get(pk=pk)
    except Permit.DoesNotExist:
        from django.http import Http404
        raise Http404
    permit = start_construction(permit, request.user)
    return Response({"started_at": permit.started_at})


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def public_register(request):
    permits = Permit.objects.select_related("application").filter(application__status__in=[
        Application.State.APPROVED, Application.State.STARTED,
    ]).order_by("-issued_at")[:100]
    return Response(RegisterSerializer(permits, many=True).data)


@api_view(["GET"])
def director_metrics(request):
    require_role(request.user, Profile.Role.DIRECTOR, Profile.Role.ADMIN)
    stats = list(Application.objects.values("status").annotate(count=Count("id")).order_by("status"))
    cases = list(Application.objects.all())
    days = [active_review_days(a) for a in cases if a.review_intervals.exists()]
    decided = [a for a in cases if a.status in (
        Application.State.REJECTED, Application.State.APPROVED, Application.State.EXPIRED, Application.State.STARTED)]
    within = sum(1 for a in decided if active_review_days(a) <= 30)
    return Response({"by_status": stats, "average_review_days": round(sum(days)/len(days), 2) if days else 0,
                     "decided_within_30_percent": round(100*within/len(decided), 2) if decided else 0})


@api_view(["GET"])
def notifications(request):
    return Response(list(Notification.objects.filter(user=request.user).order_by("-created_at")[:50].values(
        "id", "category", "message", "created_at")))


@api_view(["GET"])
def audit_log(request):
    require_role(request.user, Profile.Role.ADMIN)
    return Response(list(AuditEntry.objects.all()[:100].values("id", "actor_id", "application_id",
                                                            "action", "details", "created_at")))


@api_view(["GET"])
def private_document(request, pk, field):
    """Stream an application document only to its owner or staff assigned to the case."""
    if field not in {"site_plan", "structural_drawing", "ownership_deed"}:
        raise Http404
    app = get_case(pk)
    role = profile(request.user).role
    if role == Profile.Role.APPLICANT and app.applicant_id != request.user.pk:
        raise PermissionDenied("Not your document.")
    if role == Profile.Role.REVIEWER and not app.reviews.filter(
            department=profile(request.user).department).exists():
        raise PermissionDenied("Reviewer is not assigned to this application.")
    if role not in (Profile.Role.APPLICANT, Profile.Role.CLERK, Profile.Role.REVIEWER,
                    Profile.Role.DIRECTOR, Profile.Role.ADMIN):
        raise PermissionDenied("Not authorized.")
    drawing = getattr(app, field)
    if not drawing:
        raise Http404
    try:
        file_handle = drawing.open("rb")
    except (FileNotFoundError, OSError, ValueError):
        raise Http404
    audit(request.user, app, "document_accessed", field=field)
    from mimetypes import guess_type
    result = FileResponse(file_handle, as_attachment=True,
                          filename=Path(drawing.name).name,
                          content_type=guess_type(drawing.name)[0] or "application/octet-stream")
    result["Cache-Control"] = "private, no-store, max-age=0"
    result["X-Content-Type-Options"] = "nosniff"
    return result
\n\n@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def restore_private_document(request, pk, field):
    """Applicant-only re-upload when an older ephemeral document is missing."""
    if field not in {"site_plan", "structural_drawing", "ownership_deed"}:
        raise Http404
    app = get_case(pk)
    if app.applicant_id != request.user.pk:
        raise PermissionDenied("Only the document owner can restore a missing upload.")
    current = getattr(app, field)
    if current and current.storage.exists(current.name):
        raise ValidationError("This document is already available; replacement is not allowed.")
    uploaded = request.FILES.get("file")
    if uploaded is None:
        raise ValidationError({"file": "Select a PDF or image to restore."})
    if not uploaded.name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
        raise ValidationError({"file": "Only PDF and image files are supported."})
    if uploaded.size > 10 * 1024 * 1024:
        raise ValidationError({"file": "Maximum file size is 10 MB."})
    from django.db import transaction
    with transaction.atomic():
        current.save(uploaded.name, uploaded, save=False)
        app.save(update_fields=[field])
        audit(request.user, app, "document_restored", field=field)
    return Response({"message": "Document restored.", "field": field})
