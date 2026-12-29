"""Core persistence models for branches, imported members, identity links, roles, and jobs."""

from __future__ import annotations

import uuid

from django.db import models
from django.utils import timezone


class Branch(models.Model):
    code = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=160)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["code"]


class ImportedMemberRecord(models.Model):
    class VerificationStatus(models.TextChoices):
        IMPORTED = "imported", "Imported"
        LINKED = "linked", "Linked"
        MANUAL_VERIFICATION = "manual_verification", "Manual verification"

    source_system = models.CharField(max_length=80)
    source_record_id = models.CharField(max_length=120)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="imported_members")
    full_name = models.CharField(max_length=180)
    email = models.EmailField(blank=True)
    normalized_email = models.EmailField(blank=True, db_index=True)
    verification_status = models.CharField(
        max_length=32,
        choices=VerificationStatus.choices,
        default=VerificationStatus.IMPORTED,
        db_index=True,
    )
    requires_manual_verification = models.BooleanField(default=False)
    verification_note = models.CharField(max_length=240, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["source_system", "source_record_id"], name="unique_imported_member_source")
        ]
        ordering = ["source_system", "source_record_id"]


class ApplicationIdentity(models.Model):
    managed_subject = models.CharField(max_length=180, unique=True)
    email = models.EmailField(blank=True)
    display_name = models.CharField(max_length=180, blank=True)
    mfa_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["managed_subject"]


class IdentityInvitation(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        ACCEPTED = "accepted", "Accepted"
        EXPIRED = "expired", "Expired"
        MANUAL_VERIFICATION = "manual_verification", "Manual verification"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    imported_record = models.ForeignKey(ImportedMemberRecord, on_delete=models.PROTECT, related_name="invitations")
    token_hash = models.CharField(max_length=128, unique=True)
    intended_email = models.EmailField(blank=True)
    expires_at = models.DateTimeField(db_index=True)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    consumed_by_identity = models.ForeignKey(
        ApplicationIdentity,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="accepted_invitations",
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [models.Index(fields=["status", "expires_at"])]
        ordering = ["-created_at"]


class MembershipLink(models.Model):
    imported_record = models.OneToOneField(ImportedMemberRecord, on_delete=models.PROTECT, related_name="membership_link")
    identity = models.OneToOneField(ApplicationIdentity, on_delete=models.PROTECT, related_name="membership_link")
    verified_at = models.DateTimeField(default=timezone.now)
    invitation = models.OneToOneField(IdentityInvitation, on_delete=models.PROTECT, related_name="membership_link")

    class Meta:
        ordering = ["-verified_at"]


class RoleAssignment(models.Model):
    class Role(models.TextChoices):
        MEMBER = "member", "Member"
        FRONT_DESK = "front_desk", "Front desk"
        TRAINER = "trainer", "Trainer"
        BRANCH_MANAGER = "branch_manager", "Branch manager"
        ALL_BRANCH_MANAGER = "all_branch_manager", "All branch manager"

    identity = models.ForeignKey(ApplicationIdentity, on_delete=models.CASCADE, related_name="role_assignments")
    role = models.CharField(max_length=40, choices=Role.choices)
    branch = models.ForeignKey(Branch, null=True, blank=True, on_delete=models.PROTECT, related_name="role_assignments")
    active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(default=timezone.now)
    assigned_by = models.CharField(max_length=180)

    class Meta:
        indexes = [
            models.Index(fields=["role", "active"]),
            models.Index(fields=["identity", "active"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["identity", "role", "branch"],
                condition=models.Q(active=True),
                name="unique_active_identity_role_branch",
            )
        ]
        ordering = ["identity_id", "role", "branch_id"]


class BranchAssignment(models.Model):
    identity = models.ForeignKey(ApplicationIdentity, on_delete=models.CASCADE, related_name="branch_assignments")
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name="identity_assignments")
    active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(default=timezone.now)
    assigned_by = models.CharField(max_length=180)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["identity", "branch"],
                condition=models.Q(active=True),
                name="unique_active_identity_branch",
            )
        ]
        ordering = ["identity_id", "branch_id"]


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

