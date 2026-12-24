import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import override_settings


@pytest.mark.django_db
@override_settings(DEBUG=False)
def test_synthetic_demo_accounts_require_opt_in_and_private_password(monkeypatch):
    monkeypatch.setenv("MUNIPERMIT_DEMO_MODE", "1")
    monkeypatch.setenv("MUNIPERMIT_DEMO_PASSWORD", "LongPrivateDemoPassword!2026")
    call_command("seed_demo", verbosity=0)
    user = get_user_model().objects.get(username="demo_applicant")
    assert user.check_password("LongPrivateDemoPassword!2026")
    assert user.permit_profile.role == "applicant"


@pytest.mark.django_db
@override_settings(DEBUG=False)
def test_demo_seed_fails_closed_without_explicit_mode(monkeypatch):
    monkeypatch.delenv("MUNIPERMIT_DEMO_MODE", raising=False)
    monkeypatch.delenv("MUNIPERMIT_DEMO_PASSWORD", raising=False)
    with pytest.raises(RuntimeError):
        call_command("seed_demo", verbosity=0)
