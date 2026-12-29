import uuid

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ApplicationIdentity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("managed_subject", models.CharField(max_length=180, unique=True)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("display_name", models.CharField(blank=True, max_length=180)),
                ("mfa_verified", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["managed_subject"]},
        ),
        migrations.CreateModel(
            name="Branch",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.SlugField(max_length=80, unique=True)),
                ("name", models.CharField(max_length=160)),
                ("active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
            ],
            options={"ordering": ["code"]},
        ),
        migrations.CreateModel(
            name="ImportedMemberRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("source_system", models.CharField(max_length=80)),
                ("source_record_id", models.CharField(max_length=120)),
                ("full_name", models.CharField(max_length=180)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("normalized_email", models.EmailField(blank=True, db_index=True, max_length=254)),
                (
                    "verification_status",
                    models.CharField(
                        choices=[
                            ("imported", "Imported"),
                            ("linked", "Linked"),
                            ("manual_verification", "Manual verification"),
                        ],
                        db_index=True,
                        default="imported",
                        max_length=32,
                    ),
                ),
                ("requires_manual_verification", models.BooleanField(default=False)),
                ("verification_note", models.CharField(blank=True, max_length=240)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "branch",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="imported_members",
                        to="core.branch",
                    ),
                ),
            ],
            options={
                "ordering": ["source_system", "source_record_id"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("source_system", "source_record_id"), name="unique_imported_member_source"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="IdentityInvitation",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("token_hash", models.CharField(max_length=128, unique=True)),
                ("intended_email", models.EmailField(blank=True, max_length=254)),
                ("expires_at", models.DateTimeField(db_index=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("active", "Active"),
                            ("accepted", "Accepted"),
                            ("expired", "Expired"),
                            ("manual_verification", "Manual verification"),
                        ],
                        db_index=True,
                        default="active",
                        max_length=32,
                    ),
                ),
                ("accepted_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                (
                    "consumed_by_identity",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="accepted_invitations",
                        to="core.applicationidentity",
                    ),
                ),
                (
                    "imported_record",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="invitations",
                        to="core.importedmemberrecord",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
                "indexes": [models.Index(fields=["status", "expires_at"], name="core_identi_status_6b9d63_idx")],
            },
        ),
        migrations.CreateModel(
            name="MembershipLink",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("verified_at", models.DateTimeField(default=django.utils.timezone.now)),
                (
                    "identity",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="membership_link",
                        to="core.applicationidentity",
                    ),
                ),
                (
                    "imported_record",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="membership_link",
                        to="core.importedmemberrecord",
                    ),
                ),
                (
                    "invitation",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="membership_link",
                        to="core.identityinvitation",
                    ),
                ),
            ],
            options={"ordering": ["-verified_at"]},
        ),
        migrations.CreateModel(
            name="BranchAssignment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("active", models.BooleanField(default=True)),
                ("assigned_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("assigned_by", models.CharField(max_length=180)),
                (
                    "branch",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="identity_assignments",
                        to="core.branch",
                    ),
                ),
                (
                    "identity",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="branch_assignments",
                        to="core.applicationidentity",
                    ),
                ),
            ],
            options={
                "ordering": ["identity_id", "branch_id"],
                "constraints": [
                    models.UniqueConstraint(
                        condition=models.Q(("active", True)),
                        fields=("identity", "branch"),
                        name="unique_active_identity_branch",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="RoleAssignment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "role",
                    models.CharField(
                        choices=[
                            ("member", "Member"),
                            ("front_desk", "Front desk"),
                            ("trainer", "Trainer"),
                            ("branch_manager", "Branch manager"),
                            ("all_branch_manager", "All branch manager"),
                        ],
                        max_length=40,
                    ),
                ),
                ("active", models.BooleanField(default=True)),
                ("assigned_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("assigned_by", models.CharField(max_length=180)),
                (
                    "branch",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="role_assignments",
                        to="core.branch",
                    ),
                ),
                (
                    "identity",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="role_assignments",
                        to="core.applicationidentity",
                    ),
                ),
            ],
            options={
                "ordering": ["identity_id", "role", "branch_id"],
                "indexes": [
                    models.Index(fields=["role", "active"], name="core_roleas_role_c703e3_idx"),
                    models.Index(fields=["identity", "active"], name="core_roleas_identit_ba4738_idx"),
                ],
                "constraints": [
                    models.UniqueConstraint(
                        condition=models.Q(("active", True)),
                        fields=("identity", "role", "branch"),
                        name="unique_active_identity_role_branch",
                    )
                ],
            },
        ),
    ]
