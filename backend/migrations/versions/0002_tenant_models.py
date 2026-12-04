"""Add tenant membership and session models."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0002_tenant_models"
down_revision = "0002_tenant_membership"
branch_labels = None
depends_on = None


organization_role = postgresql.ENUM(
    "owner", "admin", "member", name="organization_role", create_type=False
)
workspace_role = postgresql.ENUM(
    "admin", "editor", "contributor", "viewer", name="workspace_role", create_type=False
)
invitation_status = postgresql.ENUM(
    "pending", "accepted", "revoked", name="invitation_status", create_type=False
)


def _rename_membership_objects(*, upgrading: bool) -> None:
    indexes = ("ix_workspace_members_organization_user", "ix_workspace_members_org_user")
    constraints = ("fk_workspace_members_workspace_org", "fk_workspace_members_workspace")
    old_index, new_index = indexes if upgrading else reversed(indexes)
    old_fk, new_fk = constraints if upgrading else reversed(constraints)
    op.execute(f"ALTER INDEX {old_index} RENAME TO {new_index}")
    op.execute(f"ALTER TABLE workspace_members RENAME CONSTRAINT {old_fk} TO {new_fk}")


def _update_creator_constraints(ondelete: str | None) -> None:
    for table in ("organizations", "workspaces"):
        name = f"{table}_created_by_fkey"
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(name, table, "users", ["created_by"], ["id"], ondelete=ondelete)


_TIMESTAMPS = {
    "organizations": "created_at",
    "workspaces": "created_at",
    "refresh_tokens": "created_at",
    "organization_members": "joined_at",
    "workspace_members": "joined_at",
}


def upgrade() -> None:
    for table, column in _TIMESTAMPS.items():
        op.alter_column(table, column, server_default=sa.func.now())
    _update_creator_constraints("RESTRICT")
    _rename_membership_objects(upgrading=True)
    for table in ("organizations", "workspaces"):
        op.drop_index(f"ix_{table}_created_by", table_name=table)
    op.create_index("ix_workspaces_organization_id", "workspaces", ["organization_id"])

    op.drop_constraint("refresh_tokens_replaced_by_id_fkey", "refresh_tokens")
    op.drop_index("ix_refresh_tokens_replaced_by_id", table_name="refresh_tokens")
    op.create_unique_constraint("uq_refresh_replacement", "refresh_tokens", ["replaced_by_id"])
    op.create_unique_constraint(
        "uq_refresh_token_id_user_family", "refresh_tokens", ["id", "user_id", "family_id"]
    )
    op.create_check_constraint("ck_refresh_token_not_self", "refresh_tokens", "replaced_by_id <> id")
    op.create_foreign_key(
        "fk_refresh_token_family_replacement", "refresh_tokens", "refresh_tokens",
        ["replaced_by_id", "user_id", "family_id"], ["id", "user_id", "family_id"],
    )
    invitation_status.create(op.get_bind())
    op.create_table(
        "invitations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("workspace_id", sa.Uuid(), nullable=True),
        sa.Column("organization_role", organization_role, nullable=True),
        sa.Column("workspace_role", workspace_role, nullable=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("invited_by", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(), nullable=False),
        sa.Column("status", invitation_status, server_default="pending", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "(workspace_id IS NULL AND organization_role IS NOT NULL AND workspace_role IS NULL) OR (workspace_id IS NOT NULL AND organization_role IS NULL AND workspace_role IS NOT NULL)",
            name="ck_invitation_target_role",
        ),
        sa.ForeignKeyConstraint(["invited_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["workspace_id", "organization_id"],
            ["workspaces.id", "workspaces.organization_id"],
            name="fk_invitations_workspace",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index(op.f("ix_invitations_email"), "invitations", ["email"], unique=False)
    op.create_index(
        op.f("ix_invitations_organization_id"), "invitations", ["organization_id"], unique=False
    )
    op.create_index(
        op.f("ix_invitations_workspace_id"), "invitations", ["workspace_id"], unique=False
    )


def downgrade() -> None:
    op.drop_table("invitations")
    invitation_status.drop(op.get_bind())
    for name in (
        "fk_refresh_token_family_replacement", "ck_refresh_token_not_self",
        "uq_refresh_token_id_user_family", "uq_refresh_replacement",
    ):
        op.drop_constraint(name, "refresh_tokens")
    op.create_foreign_key(
        "refresh_tokens_replaced_by_id_fkey", "refresh_tokens", "refresh_tokens",
        ["replaced_by_id"], ["id"],
    )
    op.create_index("ix_refresh_tokens_replaced_by_id", "refresh_tokens", ["replaced_by_id"])
    op.drop_index("ix_workspaces_organization_id", table_name="workspaces")
    for table in ("organizations", "workspaces"):
        op.create_index(f"ix_{table}_created_by", table, ["created_by"])
    _rename_membership_objects(upgrading=False)
    _update_creator_constraints(None)
    for table, column in _TIMESTAMPS.items():
        op.alter_column(table, column, server_default=None)
