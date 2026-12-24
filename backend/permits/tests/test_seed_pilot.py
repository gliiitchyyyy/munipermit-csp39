import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from permits.models import Application, Permit, Profile

pytestmark = pytest.mark.django_db


@override_settings(DEBUG=True)
def test_seed_pilot_creates_representative_cases_and_12_reviewers():
    call_command("seed_pilot", count=18, verbosity=0)
    assert Application.objects.filter(address__startswith="Fictional Pilot Plot").count() == 18
    assert Profile.objects.filter(role="reviewer", user__username__startswith="pilot_").count() == 12
    assert Application.objects.filter(status="approved").count() == 3
    assert Permit.objects.count() == 3
    with pytest.raises(CommandError):
        call_command("seed_pilot", count=18, verbosity=0)


@override_settings(DEBUG=False)
def test_pilot_seed_is_disabled_in_production():
    with pytest.raises(CommandError):
        call_command("seed_pilot", count=1, verbosity=0)
