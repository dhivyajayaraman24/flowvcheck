"""Server-side role, branch, and member-record scope helpers for domain modules."""

from __future__ import annotations

from dataclasses import dataclass

from core.models import ApplicationIdentity, Branch, ImportedMemberRecord, RoleAssignment


class PermissionDeniedForScope(PermissionError):
    pass


@dataclass(frozen=True)
class EffectiveScope:
    roles: frozenset[str]
    branch_ids: frozenset[int]
    all_branches: bool
    member_record_id: int | None = None


def effective_scope_for_identity(identity: ApplicationIdentity) -> EffectiveScope:
    assignments = RoleAssignment.objects.filter(identity=identity, active=True).select_related("branch")
    roles = frozenset(assignment.role for assignment in assignments)
    branch_ids = frozenset(assignment.branch_id for assignment in assignments if assignment.branch_id)
    all_branches = RoleAssignment.Role.ALL_BRANCH_MANAGER in roles
    member_record_id = getattr(getattr(identity, "membership_link", None), "imported_record_id", None)
    return EffectiveScope(roles=roles, branch_ids=branch_ids, all_branches=all_branches, member_record_id=member_record_id)


def can_manage_branch(identity: ApplicationIdentity, branch: Branch) -> bool:
    scope = effective_scope_for_identity(identity)
    return scope.all_branches or (
        RoleAssignment.Role.BRANCH_MANAGER in scope.roles and branch.id in scope.branch_ids
    )


def can_access_member_record(identity: ApplicationIdentity, imported_record: ImportedMemberRecord) -> bool:
    scope = effective_scope_for_identity(identity)
    if scope.member_record_id == imported_record.id:
        return True
    if scope.all_branches:
        return True
    branch_roles = {
        RoleAssignment.Role.FRONT_DESK,
        RoleAssignment.Role.BRANCH_MANAGER,
    }
    return imported_record.branch_id in scope.branch_ids and bool(scope.roles.intersection(branch_roles))


def guard_member_record(identity: ApplicationIdentity, imported_record: ImportedMemberRecord) -> None:
    if not can_access_member_record(identity, imported_record):
        raise PermissionDeniedForScope("identity is not allowed to access this member record")


def filter_member_records_for_identity(identity: ApplicationIdentity):
    scope = effective_scope_for_identity(identity)
    queryset = ImportedMemberRecord.objects.all()
    if scope.all_branches:
        return queryset
    allowed_ids = set()
    if scope.member_record_id:
        allowed_ids.add(scope.member_record_id)
    if scope.branch_ids and scope.roles.intersection({RoleAssignment.Role.FRONT_DESK, RoleAssignment.Role.BRANCH_MANAGER}):
        return queryset.filter(branch_id__in=scope.branch_ids) | queryset.filter(id__in=allowed_ids)
    return queryset.filter(id__in=allowed_ids)
