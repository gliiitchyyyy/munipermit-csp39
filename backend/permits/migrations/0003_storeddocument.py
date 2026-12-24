# Additive document storage migration: existing applications and document references stay unchanged.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("permits", "0002_issue_guard")]

    operations = [
        migrations.CreateModel(
            name="StoredDocument",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("path", models.CharField(max_length=500, unique=True)),
                ("content", models.BinaryField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
