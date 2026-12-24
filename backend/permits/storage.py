"""Database-backed private document storage for the small academic MuniPermit demo.

Documents live in Neon PostgreSQL, so Render instance restarts do not discard them.
No public URL is supported: all reads must use the role-protected document endpoint.
"""
from io import BytesIO

from django.core.files import File
from django.core.files.storage import Storage

from .models import StoredDocument


class DatabaseDocumentStorage(Storage):
    def _save(self, name, content):
        payload = b"".join(content.chunks())
        StoredDocument.objects.create(path=name, content=payload)
        return name

    def _open(self, name, mode="rb"):
        if mode not in ("rb", "r"):
            raise ValueError("Documents are read-only through the storage API.")
        try:
            data = StoredDocument.objects.only("content").get(path=name).content
        except StoredDocument.DoesNotExist as exc:
            raise FileNotFoundError("Document bytes are unavailable in persistent storage.") from exc
        return File(BytesIO(bytes(data)), name=name)

    def exists(self, name):
        return StoredDocument.objects.filter(path=name).exists()

    def size(self, name):
        try:
            return len(StoredDocument.objects.only("content").get(path=name).content)
        except StoredDocument.DoesNotExist as exc:
            raise FileNotFoundError("Document not found.") from exc

    def delete(self, name):
        if name:
            StoredDocument.objects.filter(path=name).delete()

    def url(self, name):
        raise ValueError("Private documents have no public URL.")
