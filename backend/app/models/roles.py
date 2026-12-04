from enum import StrEnum

from sqlalchemy import Enum


class OrganizationRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class WorkspaceRole(StrEnum):
    ADMIN = "admin"
    EDITOR = "editor"
    CONTRIBUTOR = "contributor"
    VIEWER = "viewer"


def organization_role_type() -> Enum:
    return Enum(OrganizationRole, name="organization_role", values_callable=_values)


def workspace_role_type() -> Enum:
    return Enum(WorkspaceRole, name="workspace_role", values_callable=_values)


def _values(enum_class: type[StrEnum]) -> list[str]:
    return [member.value for member in enum_class]
