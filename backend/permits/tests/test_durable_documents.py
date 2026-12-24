"""Document durability and owner-only recovery regressions."""
from decimal import Decimal
import pytest
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APIClient

from permits.models import Application, StoredDocument
from permits.storage import DatabaseDocumentStorage
from .test_api import actor

pytestmark = pytest.mark.django_db

DATABASE_STORAGES = {
    "default": {"BACKEND": "permits.storage.DatabaseDocumentStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


def test_uploaded_document_persists_in_postgresql_without_local_file(tmp_path):
    storage = DatabaseDocumentStorage()
    name = storage.save("private/site/reliable.pdf", ContentFile(b"%PDF-persisted"))
    assert StoredDocument.objects.filter(path=name).exists()
    assert not (tmp_path / name).exists()
    assert DatabaseDocumentStorage().open(name, "rb").read() == b"%PDF-persisted"
    assert DatabaseDocumentStorage().size(name) == len(b"%PDF-persisted")


@override_settings(STORAGES=DATABASE_STORAGES)
def test_owner_can_restore_missing_document_without_changing_permit_record():
    owner = actor("restore_owner", "applicant")
    stranger = actor("restore_stranger", "applicant")
    app = Application.objects.create(
        applicant=owner, address="Owned plot", zone="A", floors=2,
        area=Decimal("120.00"), fee=Decimal("60.00"),
        site_plan="private/site/missing-original.pdf",
        structural_drawing="private/structural/missing-drawing.pdf",
        ownership_deed="private/deed/missing-deed.pdf",
    )
    endpoint = f"/api/applications/{app.pk}/documents/site_plan/restore"
    intruder = APIClient()
    intruder.force_authenticate(stranger)
    rejected = intruder.post(endpoint, {"file": SimpleUploadedFile("plan.pdf", b"%PDF-intruder")}, format="multipart")
    assert rejected.status_code in (403, 404)
    owner_client = APIClient()
    owner_client.force_authenticate(owner)
    missing = owner_client.get(f"/api/applications/{app.pk}/documents/site_plan")
    assert missing.status_code == 404

    restored = owner_client.post(endpoint, {"file": SimpleUploadedFile(
        "restored.pdf", b"%PDF-restored-document", content_type="application/pdf",
    )}, format="multipart")
    assert restored.status_code == 200, restored.content
    app.refresh_from_db()
    assert app.status == "submitted"
    assert app.site_plan.name != "private/site/missing-original.pdf"
    assert StoredDocument.objects.filter(path=app.site_plan.name).exists()
    download = owner_client.get(f"/api/applications/{app.pk}/documents/site_plan")
    assert download.status_code == 200
    assert b"".join(download.streaming_content) == b"%PDF-restored-document"
    again = owner_client.post(endpoint, {"file": SimpleUploadedFile("repeat.pdf", b"%PDF-again")}, format="multipart")
    assert again.status_code == 400


@override_settings(STORAGES=DATABASE_STORAGES)
def test_restore_requires_allowed_document_extension():
    owner = actor("restore_validation_owner", "applicant")
    app = Application.objects.create(
        applicant=owner, address="Plot", zone="C", floors=1,
        area=Decimal("70"), fee=Decimal("50"),
        site_plan="private/site/missing.pdf",
        structural_drawing="private/structural/missing.pdf",
        ownership_deed="private/deed/missing.pdf",
    )
    client = APIClient()
    client.force_authenticate(owner)
    response = client.post(f"/api/applications/{app.pk}/documents/site_plan/restore",
                           {"file": SimpleUploadedFile("malicious.exe", b"not-a-document")}, format="multipart")
    assert response.status_code == 400
    assert not StoredDocument.objects.exists()


@override_settings(STORAGES=DATABASE_STORAGES)
def test_normal_application_upload_downloads_from_persistent_document_store():
    owner = actor("persistent_application_owner", "applicant")
    client = APIClient()
    client.force_authenticate(owner)
    def pdf(filename):
        return SimpleUploadedFile(filename, b"%PDF-fresh-test", content_type="application/pdf")
    response = client.post("/api/applications", {
        "address": "Durable plot", "zone": "A", "floors": "2", "area": "100",
        "site_plan": pdf("site.pdf"),
        "structural_drawing": pdf("drawing.pdf"),
        "ownership_deed": pdf("deed.pdf"),
    }, format="multipart")
    assert response.status_code == 201, response.content
    assert StoredDocument.objects.count() == 3
    app = Application.objects.get(pk=response.data["id"])
    assert DatabaseDocumentStorage().exists(app.site_plan.name)
    downloaded = client.get(f"/api/applications/{app.pk}/documents/site_plan")
    assert downloaded.status_code == 200
    assert downloaded["Content-Type"] == "application/pdf"
    assert downloaded["Cache-Control"].startswith("private, no-store")
    assert b"".join(downloaded.streaming_content) == b"%PDF-fresh-test"
