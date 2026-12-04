from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.user import User
    from app.models.workspace_member import WorkspaceMember


class Workspace(SQLModel, table=True):
    __tablename__ = "workspaces"
    __table_args__ = (
        UniqueConstraint("organization_id", "slug", name="uq_workspace_org_slug"),
        UniqueConstraint("id", "organization_id", name="uq_workspace_id_org"),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    organization_id: UUID = Field(foreign_key="organizations.id", ondelete="CASCADE")
    name: str = Field(max_length=150)
    slug: str = Field(max_length=150)
    description: str | None = None
    created_by: UUID = Field(foreign_key="users.id", index=True)
    is_archived: bool = Field(default=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    organization: "Organization" = Relationship(back_populates="workspaces")
    creator: "User" = Relationship(back_populates="created_workspaces")
    memberships: list["WorkspaceMember"] = Relationship(
        back_populates="workspace", passive_deletes="all"
    )
