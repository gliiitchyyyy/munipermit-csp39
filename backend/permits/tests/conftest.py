import tempfile
import pytest
from django.conf import settings

@pytest.fixture(autouse=True)
def protect_test_uploads(tmp_path):
    old = settings.MEDIA_ROOT
    old_ssl = settings.SECURE_SSL_REDIRECT
    settings.SECURE_SSL_REDIRECT = False
    settings.MEDIA_ROOT = str(tmp_path)
    yield
    settings.MEDIA_ROOT = old
    settings.SECURE_SSL_REDIRECT = old_ssl
