from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKeyConstraint, Index
from sqlmodel import Field, Relationship, SQLModel

from app.models.roles import WorkspaceRole, workspace_role_type

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.workspace import Workspace


class WorkspaceMember(SQLModel, table=True):
    __tablename__ = "workspace_members"
    __table_args__ = (
        ForeignKeyConstraint(
            ["workspace_id", "organization_id"],
            ["workspaces.id", "workspaces.organization_id"],
            name="fk_workspace_members_workspace_org",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["organization_id", "user_id"],
            ["organization_members.organization_id", "organization_members.user_id"],
            name="fk_workspace_members_organization_member",
            ondelete="CASCADE",
        ),
        Index("ix_workspace_members_organization_user", "organization_id", "user_id"),
    )

    workspace_id: UUID = Field(primary_key=True)
    organization_id: UUID
    user_id: UUID = Field(
        foreign_key="users.id", primary_key=True, index=True, ondelete="CASCADE"
    )
    role: WorkspaceRole = Field(
        default=WorkspaceRole.VIEWER,
        sa_type=workspace_role_type(),
        sa_column_kwargs={"server_default": WorkspaceRole.VIEWER.value},
    )
    joined_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    workspace: "Workspace" = Relationship(back_populates="memberships")
    user: "User" = Relationship(back_populates="workspace_memberships")
