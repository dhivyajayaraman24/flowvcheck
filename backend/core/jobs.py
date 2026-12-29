from __future__ import annotations

import uuid
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from core.models import OutboxJob


class StaleClaimError(RuntimeError):
    pass


def enqueue_outbox_job(*, stable_key: str, payload: dict[str, Any], payload_version: int = 1, eligible_at=None) -> OutboxJob:
    job, _created = OutboxJob.objects.get_or_create(
        stable_key=stable_key,
        defaults={
            "payload": payload,
            "payload_version": payload_version,
            "eligible_at": eligible_at or timezone.now(),
        },
    )
    return job


def recover_stale_claims(now=None) -> int:
    current = now or timezone.now()
    stale_before = current - timedelta(seconds=settings.OUTBOX_STALE_AFTER_SECONDS)
    return OutboxJob.objects.filter(
        state=OutboxJob.State.CLAIMED,
        claimed_at__lt=stale_before,
    ).update(
        state=OutboxJob.State.RETRY,
        claim_token="",
        claimed_at=None,
        last_error="claim expired before completion",
    )


def claim_next_job(now=None) -> OutboxJob | None:
    current = now or timezone.now()
    recover_stale_claims(current)
    token = uuid.uuid4().hex

    with transaction.atomic():
        candidates = OutboxJob.objects.select_for_update(skip_locked=True).filter(
            Q(state=OutboxJob.State.PENDING) | Q(state=OutboxJob.State.RETRY),
            eligible_at__lte=current,
        )
        job = candidates.order_by("eligible_at", "id").first()
        if job is None:
            return None
        job.state = OutboxJob.State.CLAIMED
        job.claim_token = token
        job.claimed_at = current
        job.attempts += 1
        job.last_error = ""
        job.save(update_fields=["state", "claim_token", "claimed_at", "attempts", "last_error", "updated_at"])
        return job


def mark_job_succeeded(job: OutboxJob) -> OutboxJob:
    updated = OutboxJob.objects.filter(
        id=job.id,
        state=OutboxJob.State.CLAIMED,
        claim_token=job.claim_token,
    ).update(
        state=OutboxJob.State.SUCCEEDED,
        claim_token="",
        claimed_at=None,
        last_error="",
        updated_at=timezone.now(),
    )
    if updated != 1:
        raise StaleClaimError("outbox job claim is no longer active")
    job.refresh_from_db()
    return job


def mark_job_failed(job: OutboxJob, *, error: str, retry_at=None) -> OutboxJob:
    sanitized_error = error[:240]
    if job.attempts >= settings.OUTBOX_MAX_ATTEMPTS:
        next_state = OutboxJob.State.FAILED
        eligible_at = job.eligible_at
    else:
        next_state = OutboxJob.State.RETRY
        eligible_at = retry_at or (timezone.now() + timedelta(minutes=1))
    updated = OutboxJob.objects.filter(
        id=job.id,
        state=OutboxJob.State.CLAIMED,
        claim_token=job.claim_token,
    ).update(
        state=next_state,
        eligible_at=eligible_at,
        claim_token="",
        claimed_at=None,
        last_error=sanitized_error,
        updated_at=timezone.now(),
    )
    if updated != 1:
        raise StaleClaimError("outbox job claim is no longer active")
    job.refresh_from_db()
    return job

