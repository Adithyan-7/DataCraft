from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.organization_member import OrganizationMember
    from app.models.user import User
    from app.models.workspace import Workspace


class Organization(SQLModel, table=True):
    __tablename__ = "organizations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=150)
    slug: str = Field(max_length=150, unique=True, index=True)
    description: str | None = None
    created_by: UUID = Field(foreign_key="users.id", index=True)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    creator: "User" = Relationship(back_populates="created_organizations")
    memberships: list["OrganizationMember"] = Relationship(
        back_populates="organization", passive_deletes="all"
    )
    workspaces: list["Workspace"] = Relationship(
        back_populates="organization", passive_deletes="all"
    )
