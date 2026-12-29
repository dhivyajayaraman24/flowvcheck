"""DRF endpoints and authentication for app session and invitation acceptance."""

from __future__ import annotations

import uuid

from django.db import transaction
from rest_framework import serializers, status
from rest_framework.authentication import BaseAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.identity import (
    IdentityError,
    ManagedIdentityError,
    accept_identity_invitation,
    get_or_create_application_identity,
    require_workforce_mfa,
    validate_managed_identity_token,
)
from core.permissions import effective_scope_for_identity


class InvitationAcceptSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=240, trim_whitespace=True)


class ManagedIdentityPrincipal:
    def __init__(self, claims):
        self.claims = claims
        self.is_authenticated = True


class ManagedIdentityAuthentication(BaseAuthentication):
    def authenticate(self, request):
        try:
            claims = _claims_from_request(request)
        except IdentityError as exc:
            raise AuthenticationFailed(exc.public_message) from exc
        return ManagedIdentityPrincipal(claims), claims

    def authenticate_header(self, request):
        return "Bearer"


def _bearer_token(request) -> str:
    header = request.headers.get("Authorization", "")
    prefix = "Bearer "
    if not header.startswith(prefix):
        raise ManagedIdentityError("missing bearer token")
    return header[len(prefix) :].strip()


def _claims_from_request(request):
    claims = validate_managed_identity_token(_bearer_token(request))
    require_workforce_mfa(claims)
    return claims


def _error_response(error: IdentityError, response_status: int = status.HTTP_400_BAD_REQUEST) -> Response:
    return Response({"detail": error.public_message}, status=response_status)


@api_view(["GET"])
def session(request):
    try:
        claims = _claims_from_request(request)
    except IdentityError:
        return Response({"authenticated": False, "roles": [], "scope": {"branches": [], "allBranches": False}})

    with transaction.atomic():
        identity = get_or_create_application_identity(claims)
        scope = effective_scope_for_identity(identity)

    return Response(
        {
            "authenticated": True,
            "identity": {
                "id": str(identity.id),
                "subject": identity.managed_subject,
                "displayName": identity.display_name,
            },
            "roles": sorted(scope.roles),
            "scope": {
                "branches": sorted(scope.branch_ids),
                "allBranches": scope.all_branches,
                "memberRecordId": scope.member_record_id,
            },
        }
    )


@api_view(["POST"])
@authentication_classes([ManagedIdentityAuthentication])
@permission_classes([IsAuthenticated])
def accept_invitation(request, invitation_id: uuid.UUID):
    serializer = InvitationAcceptSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        link = accept_identity_invitation(
            invitation_id=invitation_id,
            raw_token=serializer.validated_data["token"],
            claims=request.auth,
            correlation_id=request.headers.get("X-Correlation-ID", ""),
        )
    except IdentityError as exc:
        return _error_response(exc)

    return Response(
        {
            "status": "linked",
            "membershipLinkId": link.id,
            "importedRecordId": link.imported_record_id,
        },
        status=status.HTTP_200_OK,
    )
