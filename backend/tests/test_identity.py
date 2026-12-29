"""Identity domain and API tests for invitation linking, MFA, and endpoint boundaries."""

import base64
import hashlib
import hmac
import json
from datetime import timedelta

from django.conf import settings
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from core.identity import (
    InvitationAlreadyUsedError,
    ManualVerificationRequiredError,
    ManagedIdentityError,
    accept_identity_invitation,
    assign_role,
    create_identity_invitation,
    validate_managed_identity_token,
)
from core.models import ApplicationIdentity, Branch, ImportedMemberRecord, MembershipLink, RoleAssignment


def signed_managed_token(payload):
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii")
    body = body.rstrip("=")
    signature = hmac.new(
        settings.MANAGED_IDENTITY_SHARED_SECRET.encode("utf-8"), body.encode("ascii"), hashlib.sha256
    ).hexdigest()
    return f"{body}.{signature}"


@override_settings(MANAGED_IDENTITY_SHARED_SECRET="managed-identity-test-secret")
class IdentityInvitationTests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(code="riverside", name="Riverside")

    def imported_member(self, source_id, email="member@example.test"):
        return ImportedMemberRecord.objects.create(
            source_system="migration",
            source_record_id=source_id,
            branch=self.branch,
            full_name=f"Member {source_id}",
            email=email,
            normalized_email=email,
        )

    # feature_id 80ae5780be1c4626a67d71b6c949a148, run_id 80ae5780be1c4626a67d71b6c949a148,
    # task_id TASK-002, acceptance_criterion AC-003:
    # verifies a verified invitation links only its intended imported record and cannot be reused by a second account.
    def test_ac_003_verified_invitation_links_intended_record_once(self):
        intended = self.imported_member("GM-1001", "first@example.test")
        other_record = self.imported_member("GM-1002", "second@example.test")
        invitation = create_identity_invitation(imported_record=intended, raw_token="invite-one")

        link = accept_identity_invitation(
            invitation_id=invitation.id,
            raw_token="invite-one",
            claims=validate_managed_identity_token(
                signed_managed_token({"sub": "member-subject-1", "email": "first@example.test", "scp": "member"})
            ),
        )

        self.assertEqual(link.imported_record_id, intended.id)
        self.assertFalse(MembershipLink.objects.filter(imported_record=other_record).exists())
        with self.assertRaises(InvitationAlreadyUsedError):
            accept_identity_invitation(
                invitation_id=invitation.id,
                raw_token="invite-one",
                claims=validate_managed_identity_token(
                    signed_managed_token({"sub": "member-subject-2", "email": "second@example.test", "scp": "member"})
                ),
            )
        self.assertEqual(MembershipLink.objects.filter(imported_record=intended).count(), 1)
        intended.refresh_from_db()
        self.assertEqual(intended.verification_status, ImportedMemberRecord.VerificationStatus.LINKED)

    # feature_id 80ae5780be1c4626a67d71b6c949a148, run_id 80ae5780be1c4626a67d71b6c949a148,
    # task_id TASK-002, acceptance_criterion AC-004:
    # verifies an ambiguous imported address is left unlinked and marked for staff verification.
    def test_ac_004_ambiguous_address_leaves_record_unlinked_for_staff_verification(self):
        first = self.imported_member("GM-2001", "shared@example.test")
        self.imported_member("GM-2002", "shared@example.test")
        invitation = create_identity_invitation(imported_record=first, raw_token="invite-ambiguous")

        with self.assertRaises(ManualVerificationRequiredError):
            accept_identity_invitation(
                invitation_id=invitation.id,
                raw_token="invite-ambiguous",
                claims=validate_managed_identity_token(
                    signed_managed_token({"sub": "member-subject-3", "email": "shared@example.test", "scp": "member"})
                ),
            )

        first.refresh_from_db()
        invitation.refresh_from_db()
        self.assertFalse(MembershipLink.objects.filter(imported_record=first).exists())
        self.assertTrue(first.requires_manual_verification)
        self.assertEqual(first.verification_status, ImportedMemberRecord.VerificationStatus.MANUAL_VERIFICATION)
        self.assertEqual(invitation.status, invitation.Status.MANUAL_VERIFICATION)

    def test_staff_scope_requires_mfa_before_session_roles_are_returned(self):
        identity = ApplicationIdentity.objects.create(managed_subject="front-desk-1", email="desk@example.test")
        assign_role(identity=identity, role=RoleAssignment.Role.FRONT_DESK, branch=self.branch, assigned_by="system")

        response = self.client.get(
            reverse("session"),
            HTTP_AUTHORIZATION=f"Bearer {signed_managed_token({'sub': 'front-desk-1', 'email': 'desk@example.test', 'scp': 'staff'})}",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["authenticated"], False)

    def test_session_returns_effective_app_scope_for_navigation_only(self):
        identity = ApplicationIdentity.objects.create(managed_subject="manager-1", email="manager@example.test")
        assign_role(identity=identity, role=RoleAssignment.Role.BRANCH_MANAGER, branch=self.branch, assigned_by="system")

        response = self.client.get(
            reverse("session"),
            HTTP_AUTHORIZATION=(
                f"Bearer {signed_managed_token({'sub': 'manager-1', 'email': 'manager@example.test', 'scp': 'staff', 'mfa': True})}"
            ),
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["authenticated"], True)
        self.assertEqual(payload["roles"], [RoleAssignment.Role.BRANCH_MANAGER])
        self.assertEqual(payload["scope"]["branches"], [self.branch.id])

    def test_managed_identity_validation_fails_closed_without_provider_secret(self):
        token = signed_managed_token({"sub": "missing-secret-subject", "email": "member@example.test", "scp": "member"})

        with override_settings(MANAGED_IDENTITY_SHARED_SECRET=""):
            with self.assertRaises(ManagedIdentityError):
                validate_managed_identity_token(token)

    def test_accept_invitation_endpoint_uses_bearer_identity_and_does_not_echo_token(self):
        imported = self.imported_member("GM-3001", "endpoint@example.test")
        invitation = create_identity_invitation(imported_record=imported, raw_token="endpoint-token")
        token = signed_managed_token(
            {
                "sub": "endpoint-member",
                "email": "endpoint@example.test",
                "scp": "member",
                "exp": int((timezone.now() + timedelta(minutes=5)).timestamp()),
            }
        )

        response = self.client.post(
            reverse("accept-invitation", kwargs={"invitation_id": invitation.id}),
            data=json.dumps({"token": "endpoint-token"}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["status"], "linked")
        self.assertNotIn("endpoint-token", json.dumps(payload))

    def test_accept_invitation_endpoint_rejects_missing_authorization(self):
        imported = self.imported_member("GM-3002", "unauthorized@example.test")
        invitation = create_identity_invitation(imported_record=imported, raw_token="auth-token")

        response = self.client.post(
            reverse("accept-invitation", kwargs={"invitation_id": invitation.id}),
            data=json.dumps({"token": "auth-token"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertFalse(MembershipLink.objects.filter(imported_record=imported).exists())

    def test_accept_invitation_endpoint_rejects_invalid_authorization(self):
        imported = self.imported_member("GM-3003", "invalid-auth@example.test")
        invitation = create_identity_invitation(imported_record=imported, raw_token="invalid-auth-token")

        response = self.client.post(
            reverse("accept-invitation", kwargs={"invitation_id": invitation.id}),
            data=json.dumps({"token": "invalid-auth-token"}),
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer malformed-token",
        )

        self.assertEqual(response.status_code, 401)
        self.assertFalse(MembershipLink.objects.filter(imported_record=imported).exists())

    def test_accept_invitation_endpoint_rejects_invalid_body(self):
        imported = self.imported_member("GM-3004", "invalid-body@example.test")
        invitation = create_identity_invitation(imported_record=imported, raw_token="body-token")
        token = signed_managed_token(
            {
                "sub": "invalid-body-member",
                "email": "invalid-body@example.test",
                "scp": "member",
                "exp": int((timezone.now() + timedelta(minutes=5)).timestamp()),
            }
        )

        response = self.client.post(
            reverse("accept-invitation", kwargs={"invitation_id": invitation.id}),
            data=json.dumps({}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(MembershipLink.objects.filter(imported_record=imported).exists())
