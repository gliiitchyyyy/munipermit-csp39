import tempfile
import pytest
from django.conf import settings

@pytest.fixture(autouse=True)
def protect_test_uploads(tmp_path):
    old = settings.MEDIA_ROOT
    settings.MEDIA_ROOT = str(tmp_path)
    yield
    settings.MEDIA_ROOT = old
