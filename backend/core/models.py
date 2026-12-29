from __future__ import annotations

from django.db import models
from django.utils import timezone


class AuditEvent(models.Model):
    actor = models.CharField(max_length=160)
    source = models.CharField(max_length=80)
    record_type = models.CharField(max_length=120)
    record_id = models.CharField(max_length=120)
    branch = models.CharField(max_length=120, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    changes = models.JSONField(default=dict)
    correlation_id = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["-timestamp", "-id"]


class OutboxJob(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", "Pending"
        CLAIMED = "claimed", "Claimed"
        RETRY = "retry", "Retry"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"

    stable_key = models.CharField(max_length=180, unique=True)
    payload_version = models.PositiveIntegerField(default=1)
    payload = models.JSONField(default=dict)
    eligible_at = models.DateTimeField(default=timezone.now, db_index=True)
    state = models.CharField(max_length=24, choices=State.choices, default=State.PENDING, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    claimed_at = models.DateTimeField(null=True, blank=True)
    claim_token = models.CharField(max_length=64, blank=True)
    last_error = models.CharField(max_length=240, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["state", "eligible_at"]),
            models.Index(fields=["claim_token"]),
        ]
        ordering = ["eligible_at", "id"]

    @property
    def terminal(self) -> bool:
        return self.state in {self.State.SUCCEEDED, self.State.FAILED}

