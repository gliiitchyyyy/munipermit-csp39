from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Q

FILE_TYPES = ["pdf", "png", "jpg", "jpeg"]


class Profile(models.Model):
    class Role(models.TextChoices):
        APPLICANT = "applicant", "Applicant"
        CLERK = "clerk", "Clerk"
        REVIEWER = "reviewer", "Reviewer"
        DIRECTOR = "director", "Director"
        ADMIN = "admin", "Admin"

    class Department(models.TextChoices):
        ZONING = "zoning", "Zoning"
        STRUCTURAL = "structural", "Structural"
        FIRE = "fire", "Fire"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="permit_profile")
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.APPLICANT)
    department = models.CharField(max_length=16, choices=Department.choices, blank=True)
    email_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username + " (" + self.role + ")"


class Application(models.Model):
    class State(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        IN_REVIEW = "in_review", "In review"
        INFO_REQUESTED = "info_requested", "Info requested"
        REJECTED = "rejected", "Rejected"
        LAPSED = "lapsed", "Lapsed"
        APPROVED = "approved", "Approved"
        EXPIRED = "expired", "Expired"
        STARTED = "construction_started", "Construction started"

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="permit_applications")
    address = models.CharField(max_length=300)
    zone = models.CharField(max_length=1, choices=[(x, x) for x in "ABC"])
    floors = models.PositiveSmallIntegerField()
    area = models.DecimalField(max_digits=10, decimal_places=2)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    site_plan = models.FileField(upload_to="private/site/", validators=[FileExtensionValidator(FILE_TYPES)])
    structural_drawing = models.FileField(upload_to="private/structural/", validators=[FileExtensionValidator(FILE_TYPES)])
    ownership_deed = models.FileField(upload_to="private/deed/", validators=[FileExtensionValidator(FILE_TYPES)])
    status = models.CharField(max_length=24, choices=State.choices, default=State.SUBMITTED, db_index=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return "Application #" + str(self.pk)


class Receipt(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name="receipt")
    reference = models.CharField(max_length=120)
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    verified_at = models.DateTimeField(null=True, blank=True)


class DepartmentReview(models.Model):
    class Decision(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        CONDITIONAL = "conditional", "Approved with conditions"
        REJECTED = "rejected", "Rejected"

    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="reviews")
    department = models.CharField(max_length=16, choices=Profile.Department.choices)
    decision = models.CharField(max_length=16, choices=Decision.choices, default=Decision.PENDING)
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    notes = models.TextField(blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["application", "department"], name="one_review_per_department")]


class ReviewInterval(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="review_intervals")
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["application"], condition=Q(ended_at__isnull=True),
                                                name="one_open_review_interval")]


class InformationRequest(models.Model):
    review = models.ForeignKey(DepartmentReview, on_delete=models.CASCADE, related_name="information_requests")
    question = models.TextField()
    requested_at = models.DateTimeField()
    due_at = models.DateTimeField()
    replied_at = models.DateTimeField(null=True, blank=True)
    response = models.TextField(blank=True)


class PermitCounter(models.Model):
    year = models.PositiveIntegerField(unique=True)
    next_value = models.PositiveIntegerField(default=1)


class Permit(models.Model):
    application = models.OneToOneField(Application, on_delete=models.PROTECT, related_name="permit")
    number = models.CharField(max_length=30, unique=True)
    issued_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    extended = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    conditions = models.TextField(blank=True)


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, null=True, blank=True)
    category = models.CharField(max_length=48)
    message = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "application", "category"],
                                                name="one_notification_per_threshold")]


class AuditEntry(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, null=True, blank=True)
    action = models.CharField(max_length=70)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

class StoredDocument(models.Model):
    """Private binary content retained in Neon across Render redeployments."""
    path = models.CharField(max_length=500, unique=True)
    content = models.BinaryField()
    created_at = models.DateTimeField(auto_now_add=True)

