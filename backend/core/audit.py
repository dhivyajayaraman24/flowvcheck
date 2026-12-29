from __future__ import annotations

from collections.abc import Mapping

from core.models import AuditEvent


def record_audit_event(
    *,
    actor: str,
    source: str,
    record_type: str,
    record_id: str,
    branch: str = "",
    changes: Mapping[str, object] | None = None,
    correlation_id: str = "",
) -> AuditEvent:
    return AuditEvent.objects.create(
        actor=actor,
        source=source,
        record_type=record_type,
        record_id=record_id,
        branch=branch,
        changes=dict(changes or {}),
        correlation_id=correlation_id,
    )

