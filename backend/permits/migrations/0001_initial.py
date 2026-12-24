# Generated initial migration for the MuniPermit academic MVP.
from django.conf import settings
from django.core import validators
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]

    operations = [
        migrations.CreateModel(
            name="Application",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("address", models.CharField(max_length=300)),
                ("zone", models.CharField(choices=[("A", "A"), ("B", "B"), ("C", "C")], max_length=1)),
                ("floors", models.PositiveSmallIntegerField()),
                ("area", models.DecimalField(decimal_places=2, max_digits=10)),
                ("fee", models.DecimalField(decimal_places=2, max_digits=10)),
                ("site_plan", models.FileField(upload_to="private/site/", validators=[validators.FileExtensionValidator(["pdf", "png", "jpg", "jpeg"])])),
                ("structural_drawing", models.FileField(upload_to="private/structural/", validators=[validators.FileExtensionValidator(["pdf", "png", "jpg", "jpeg"])])),
                ("ownership_deed", models.FileField(upload_to="private/deed/", validators=[validators.FileExtensionValidator(["pdf", "png", "jpg", "jpeg"])])),
                ("status", models.CharField(choices=[("submitted","Submitted"),("in_review","In review"),("info_requested","Info requested"),("rejected","Rejected"),("lapsed","Lapsed"),("approved","Approved"),("expired","Expired"),("construction_started","Construction started")], db_index=True, default="submitted", max_length=24)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("applicant", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="permit_applications", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="Profile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("role", models.CharField(choices=[("applicant","Applicant"),("clerk","Clerk"),("reviewer","Reviewer"),("director","Director"),("admin","Admin")], default="applicant", max_length=16)),
                ("department", models.CharField(blank=True, choices=[("zoning","Zoning"),("structural","Structural"),("fire","Fire")], max_length=16)),
                ("email_verified", models.BooleanField(default=False)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="permit_profile", to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="PermitCounter",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("year", models.PositiveIntegerField(unique=True)),
                ("next_value", models.PositiveIntegerField(default=1)),
            ],
        ),
        migrations.CreateModel(
            name="DepartmentReview",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("department", models.CharField(choices=[("zoning","Zoning"),("structural","Structural"),("fire","Fire")], max_length=16)),
                ("decision", models.CharField(choices=[("pending","Pending"),("approved","Approved"),("conditional","Approved with conditions"),("rejected","Rejected")], default="pending", max_length=16)),
                ("notes", models.TextField(blank=True)),
                ("decided_at", models.DateTimeField(blank=True, null=True)),
                ("application", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="permits.application")),
                ("reviewer", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("application","department"), name="one_review_per_department")]},
        ),
        migrations.CreateModel(
            name="ReviewInterval",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("started_at", models.DateTimeField()),
                ("ended_at", models.DateTimeField(blank=True, null=True)),
                ("application", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="review_intervals", to="permits.application")),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("application",), condition=models.Q(ended_at__isnull=True), name="one_open_review_interval")]},
        ),
        migrations.CreateModel(
            name="InformationRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question", models.TextField()),
                ("requested_at", models.DateTimeField()),
                ("due_at", models.DateTimeField()),
                ("replied_at", models.DateTimeField(blank=True, null=True)),
                ("response", models.TextField(blank=True)),
                ("review", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="information_requests", to="permits.departmentreview")),
            ],
        ),
        migrations.CreateModel(
            name="Receipt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reference", models.CharField(max_length=120)),
                ("verified", models.BooleanField(default=False)),
                ("verified_at", models.DateTimeField(blank=True, null=True)),
                ("application", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="receipt", to="permits.application")),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name="Permit",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=30, unique=True)),
                ("issued_at", models.DateTimeField()),
                ("expires_at", models.DateTimeField()),
                ("extended", models.BooleanField(default=False)),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("conditions", models.TextField(blank=True)),
                ("application", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="permit", to="permits.application")),
            ],
        ),
        migrations.CreateModel(
            name="Notification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(max_length=48)),
                ("message", models.CharField(max_length=300)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("application", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to="permits.application")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("user","application","category"), name="one_notification_per_threshold")]},
        ),
        migrations.CreateModel(
            name="AuditEntry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(max_length=70)),
                ("details", models.JSONField(blank=True, default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ("application", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to="permits.application")),
            ],
            options={"ordering": ["-created_at", "-id"]},
        ),
    ]
