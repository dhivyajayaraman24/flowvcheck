"""Managed identity, invitation linking, assignment, and audit domain services."""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import os
import uuid
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from core.audit import record_audit_event
from core.models import (
    ApplicationIdentity,
    BranchAssignment,
    IdentityInvitation,
    ImportedMemberRecord,
    MembershipLink,
    RoleAssignment,
)


INVITATION_EXPIRY_DAYS = int(os.environ.get("INVITATION_EXPIRY_DAYS", "14"))
SHARED_ADDRESS_MARKERS = {"frontdesk@", "info@", "admin@", "office@", "team@"}


class IdentityError(RuntimeError):
    public_message = "Identity request could not be completed."


class ManagedIdentityError(IdentityError):
    public_message = "Managed identity token is invalid."


class MfaRequiredError(IdentityError):
    public_message = "Workforce MFA is required."


class InvitationInvalidError(IdentityError):
    public_message = "Invitation is invalid."


class InvitationExpiredError(IdentityError):
    public_message = "Invitation has expired."


class InvitationAlreadyUsedError(IdentityError):
    public_message = "Invitation has already been used."


class ManualVerificationRequiredError(IdentityError):
    public_message = "Staff verification is required before this record can be linked."


@dataclass(frozen=True)
class ManagedIdentityClaims:
    subject: str
    email: str = ""
    display_name: str = ""
    mfa_verified: bool = False
    scopes: tuple[str, ...] = ()


def normalize_email(email: str) -> str:
    return email.strip().casefold()


def hash_invitation_token(raw_token: str) -> str:
    secret = settings.SECRET_KEY.encode("utf-8")
    return hmac.new(secret, raw_token.encode("utf-8"), hashlib.sha256).hexdigest()


def _signing_secret() -> str:
    secret = getattr(settings, "MANAGED_IDENTITY_SHARED_SECRET", "")
    if not secret:
        raise ManagedIdentityError("managed identity signing credential is not configured")
    return secret


def _decode_json_segment(segment: str) -> dict[str, Any]:
    try:
        padding = "=" * (-len(segment) % 4)
        decoded = base64.urlsafe_b64decode((segment + padding).encode("ascii"))
        payload = json.loads(decoded.decode("utf-8"))
    except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManagedIdentityError("token payload is invalid") from exc
    if not isinstance(payload, dict):
        raise ManagedIdentityError("token payload must be an object")
    return payload


def validate_managed_identity_token(token: str) -> ManagedIdentityClaims:
    """Validate a provider-issued token without exposing provider details to callers."""
    try:
        payload_segment, signature = token.split(".", 1)
    except ValueError as exc:
        raise ManagedIdentityError("token is malformed") from exc

    expected = hmac.new(_signing_secret().encode("utf-8"), payload_segment.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise ManagedIdentityError("token signature is invalid")

    payload = _decode_json_segment(payload_segment)
    subject = str(payload.get("sub", "")).strip()
    if not subject:
        raise ManagedIdentityError("token subject is missing")

    expires_at = int(payload.get("exp", 0) or 0)
    if expires_at and expires_at < int(timezone.now().timestamp()):
        raise ManagedIdentityError("token is expired")

    scopes = payload.get("scp", ())
    if isinstance(scopes, str):
        scope_tuple = tuple(scope for scope in scopes.split(" ") if scope)
    elif isinstance(scopes, list):
        scope_tuple = tuple(str(scope) for scope in scopes)
    else:
        scope_tuple = ()

    return ManagedIdentityClaims(
        subject=subject,
        email=normalize_email(str(payload.get("email", ""))),
        display_name=str(payload.get("name", "")).strip(),
        mfa_verified=bool(payload.get("mfa", False)),
        scopes=scope_tuple,
    )


def require_workforce_mfa(claims: ManagedIdentityClaims) -> None:
    if "staff" in claims.scopes and not claims.mfa_verified:
        raise MfaRequiredError("staff scope requires MFA")


def get_or_create_application_identity(claims: ManagedIdentityClaims) -> ApplicationIdentity:
    identity, created = ApplicationIdentity.objects.get_or_create(
        managed_subject=claims.subject,
        defaults={
            "email": claims.email,
            "display_name": claims.display_name,
            "mfa_verified": claims.mfa_verified,
        },
    )
    if not created:
        updates: list[str] = []
        if identity.email != claims.email:
            identity.email = claims.email
            updates.append("email")
        if identity.display_name != claims.display_name:
            identity.display_name = claims.display_name
            updates.append("display_name")
        if identity.mfa_verified != claims.mfa_verified:
            identity.mfa_verified = claims.mfa_verified
            updates.append("mfa_verified")
        if updates:
            updates.append("updated_at")
            identity.save(update_fields=updates)
    return identity


def address_needs_manual_verification(imported_record: ImportedMemberRecord) -> bool:
    normalized = normalize_email(imported_record.email)
    if not normalized or any(normalized.startswith(marker) for marker in SHARED_ADDRESS_MARKERS):
        return True

    matches = ImportedMemberRecord.objects.filter(normalized_email=normalized)
    if imported_record.pk:
        matches = matches.exclude(pk=imported_record.pk)
    return matches.exists()


def create_identity_invitation(*, imported_record: ImportedMemberRecord, raw_token: str | None = None, now=None) -> IdentityInvitation:
    current = now or timezone.now()
    token = raw_token or uuid.uuid4().hex
    normalized = normalize_email(imported_record.email)
    manual = address_needs_manual_verification(imported_record)
    if imported_record.normalized_email != normalized or imported_record.requires_manual_verification != manual:
        imported_record.normalized_email = normalized
        imported_record.requires_manual_verification = manual
        if manual:
            imported_record.verification_status = ImportedMemberRecord.VerificationStatus.MANUAL_VERIFICATION
            imported_record.verification_note = "Address requires staff verification."
        imported_record.save(
            update_fields=[
                "normalized_email",
                "requires_manual_verification",
                "verification_status",
                "verification_note",
                "updated_at",
            ]
        )

    return IdentityInvitation.objects.create(
        id=uuid.uuid4(),
        imported_record=imported_record,
        token_hash=hash_invitation_token(token),
        intended_email=normalized,
        expires_at=current + timedelta(days=INVITATION_EXPIRY_DAYS),
    )


def accept_identity_invitation(
    *,
    invitation_id: uuid.UUID | str,
    raw_token: str,
    claims: ManagedIdentityClaims,
    correlation_id: str = "",
    now=None,
) -> MembershipLink:
    current = now or timezone.now()
    require_workforce_mfa(claims)

    with transaction.atomic():
        invitation = (
            IdentityInvitation.objects.select_for_update()
            .select_related("imported_record", "imported_record__branch")
            .get(id=invitation_id)
        )
        if invitation.accepted_at or invitation.status == IdentityInvitation.Status.ACCEPTED:
            raise InvitationAlreadyUsedError("invitation is already consumed")
        if invitation.status == IdentityInvitation.Status.MANUAL_VERIFICATION:
            raise ManualVerificationRequiredError("invitation requires staff verification")
        if invitation.expires_at <= current:
            invitation.status = IdentityInvitation.Status.EXPIRED
            invitation.save(update_fields=["status"])
            raise InvitationExpiredError("invitation is expired")
        if not hmac.compare_digest(invitation.token_hash, hash_invitation_token(raw_token)):
            raise InvitationInvalidError("invitation token mismatch")

        imported_record = invitation.imported_record
        if address_needs_manual_verification(imported_record):
            imported_record.requires_manual_verification = True
            imported_record.verification_status = ImportedMemberRecord.VerificationStatus.MANUAL_VERIFICATION
            imported_record.verification_note = "Address requires staff verification."
            imported_record.save(
                update_fields=[
                    "requires_manual_verification",
                    "verification_status",
                    "verification_note",
                    "updated_at",
                ]
            )
            invitation.status = IdentityInvitation.Status.MANUAL_VERIFICATION
            invitation.save(update_fields=["status"])
            raise ManualVerificationRequiredError("imported record requires staff verification")

        identity = get_or_create_application_identity(claims)
        try:
            link = MembershipLink.objects.create(
                imported_record=imported_record,
                identity=identity,
                invitation=invitation,
                verified_at=current,
            )
        except IntegrityError as exc:
            raise InvitationAlreadyUsedError("membership record or identity is already linked") from exc

        imported_record.verification_status = ImportedMemberRecord.VerificationStatus.LINKED
        imported_record.requires_manual_verification = False
        imported_record.verification_note = ""
        imported_record.save(
            update_fields=[
                "verification_status",
                "requires_manual_verification",
                "verification_note",
                "updated_at",
            ]
        )
        invitation.status = IdentityInvitation.Status.ACCEPTED
        invitation.accepted_at = current
        invitation.consumed_by_identity = identity
        invitation.save(update_fields=["status", "accepted_at", "consumed_by_identity"])
        record_audit_event(
            actor=identity.managed_subject,
            source="identity",
            record_type="membership_link",
            record_id=str(link.id),
            branch=imported_record.branch.code,
            changes={"imported_record_id": imported_record.id, "invitation_id": str(invitation.id)},
            correlation_id=correlation_id,
        )
        return link


def assign_role(
    *,
    identity: ApplicationIdentity,
    role: str,
    assigned_by: str,
    branch=None,
    correlation_id: str = "",
) -> RoleAssignment:
    assignment, created = RoleAssignment.objects.get_or_create(
        identity=identity,
        role=role,
        branch=branch,
        active=True,
        defaults={"assigned_by": assigned_by},
    )
    if created:
        record_audit_event(
            actor=assigned_by,
            source="identity",
            record_type="role_assignment",
            record_id=str(assignment.id),
            branch=branch.code if branch else "",
            changes={"role": role, "identity_id": identity.id, "active": True},
            correlation_id=correlation_id,
        )
    return assignment


def assign_branch(
    *,
    identity: ApplicationIdentity,
    branch,
    assigned_by: str,
    correlation_id: str = "",
) -> BranchAssignment:
    assignment, created = BranchAssignment.objects.get_or_create(
        identity=identity,
        branch=branch,
        active=True,
        defaults={"assigned_by": assigned_by},
    )
    if created:
        record_audit_event(
            actor=assigned_by,
            source="identity",
            record_type="branch_assignment",
            record_id=str(assignment.id),
            branch=branch.code,
            changes={"identity_id": identity.id, "branch_id": branch.id, "active": True},
            correlation_id=correlation_id,
        )
    return assignment
