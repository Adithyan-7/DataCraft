from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.organization import Organization
    from app.models.organization_member import OrganizationMember
    from app.models.refresh_token import RefreshToken
    from app.models.workspace import Workspace
    from app.models.workspace_member import WorkspaceMember


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    username: str = Field(max_length=100, unique=True)
    email: str = Field(max_length=255, unique=True, index=True)
    hashed_password: str
    full_name: str | None = Field(default=None, max_length=150)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)

    created_organizations: list["Organization"] = Relationship(
        back_populates="creator", passive_deletes="all"
    )
    created_workspaces: list["Workspace"] = Relationship(
        back_populates="creator", passive_deletes="all"
    )
    organization_memberships: list["OrganizationMember"] = Relationship(
        back_populates="user", passive_deletes="all"
    )
    workspace_memberships: list["WorkspaceMember"] = Relationship(
        back_populates="user", passive_deletes="all"
    )
    refresh_tokens: list["RefreshToken"] = Relationship(
        back_populates="user", passive_deletes="all"
    )
