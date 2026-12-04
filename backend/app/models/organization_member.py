from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime
from sqlmodel import Field, Relationship, SQLModel

from app.models.roles import OrganizationRole, organization_role_type

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.user import User


class OrganizationMember(SQLModel, table=True):
    __tablename__ = "organization_members"

    organization_id: UUID = Field(
        foreign_key="organizations.id", primary_key=True, ondelete="CASCADE"
    )
    user_id: UUID = Field(
        foreign_key="users.id", primary_key=True, index=True, ondelete="CASCADE"
    )
    role: OrganizationRole = Field(
        default=OrganizationRole.MEMBER,
        sa_type=organization_role_type(),
        sa_column_kwargs={"server_default": OrganizationRole.MEMBER.value},
    )
    joined_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    organization: "Organization" = Relationship(back_populates="memberships")
    user: "User" = Relationship(back_populates="organization_memberships")
