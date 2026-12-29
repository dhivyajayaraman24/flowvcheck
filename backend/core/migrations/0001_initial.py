from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("actor", models.CharField(max_length=160)),
                ("source", models.CharField(max_length=80)),
                ("record_type", models.CharField(max_length=120)),
                ("record_id", models.CharField(max_length=120)),
                ("branch", models.CharField(blank=True, max_length=120)),
                ("timestamp", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("changes", models.JSONField(default=dict)),
                ("correlation_id", models.CharField(blank=True, max_length=120)),
            ],
            options={"ordering": ["-timestamp", "-id"]},
        ),
        migrations.CreateModel(
            name="OutboxJob",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("stable_key", models.CharField(max_length=180, unique=True)),
                ("payload_version", models.PositiveIntegerField(default=1)),
                ("payload", models.JSONField(default=dict)),
                ("eligible_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("state", models.CharField(choices=[("pending", "Pending"), ("claimed", "Claimed"), ("retry", "Retry"), ("succeeded", "Succeeded"), ("failed", "Failed")], db_index=True, default="pending", max_length=24)),
                ("attempts", models.PositiveIntegerField(default=0)),
                ("claimed_at", models.DateTimeField(blank=True, null=True)),
                ("claim_token", models.CharField(blank=True, max_length=64)),
                ("last_error", models.CharField(blank=True, max_length=240)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "ordering": ["eligible_at", "id"],
                "indexes": [
                    models.Index(fields=["state", "eligible_at"], name="core_outbox_state_e5ca91_idx"),
                    models.Index(fields=["claim_token"], name="core_outbox_claim_t_6bf2e7_idx"),
                ],
            },
        ),
    ]

