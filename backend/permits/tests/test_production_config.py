import os
import subprocess
import sys

import pytest


def django_config(extra_env):
    env = os.environ.copy()
    for name in ("DATABASE_URL", "DJANGO_ALLOWED_HOSTS", "DJANGO_CORS_ORIGINS", "DJANGO_DEBUG", "DJANGO_SECRET_KEY", "DJANGO_EMAIL_BACKEND", "POSTGRES_HOST", "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "ALLOW_EPHEMERAL_DEMO_FILES"):
        env.pop(name, None)
    env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-c",
         "import django; from django.conf import settings; "
         "print(settings.DATABASES['default']['ENGINE']);"
         "print(settings.DEBUG);"
         "print(settings.CORS_ALLOWED_ORIGINS);"
         "print(settings.SECURE_SSL_REDIRECT)"],
        capture_output=True, text=True, env=env,
    )


def test_production_neon_url_and_allowed_vercel_origin():
    result = django_config({
        "DJANGO_DEBUG": "0",
        "DJANGO_SECRET_KEY": "test-only-strong-key-12345678901234567890",
        "DATABASE_URL": "postgresql://demo:dummy@db.example.invalid:5432/mpermit?sslmode=require",
        "DJANGO_ALLOWED_HOSTS": "munipermit-api.onrender.com",
        "DJANGO_CORS_ORIGINS": "https://munipermit-csp39.vercel.app",
        "ALLOW_EPHEMERAL_DEMO_FILES": "1",
    })
    assert result.returncode == 0, result.stderr
    assert "django.db.backends.postgresql" in result.stdout
    assert "https://munipermit-csp39.vercel.app" in result.stdout
    assert "True" in result.stdout


def test_production_rejects_missing_postgresql_configuration():
    result = django_config({
        "DJANGO_DEBUG": "0",
        "DJANGO_SECRET_KEY": "test-only-strong-key-12345678901234567890",
    })
    assert result.returncode != 0
    assert "DATABASE_URL" in result.stderr


def test_production_rejects_insecure_secret_key():
    result = django_config({
        "DJANGO_DEBUG": "0",
        "DJANGO_SECRET_KEY": "dev-only-unsafe-secret",
        "DATABASE_URL": "postgresql://demo:dummy@db.example.invalid:5432/mpermit",
    })
    assert result.returncode != 0
