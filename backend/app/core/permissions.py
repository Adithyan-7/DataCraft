from enum import StrEnum
from typing import Final

from app.models.roles import WorkspaceRole


class Permission(StrEnum):
    WORKSPACE_VIEW = "workspace:view"
    WORKSPACE_UPDATE = "workspace:update"
    DATASET_READ = "dataset:read"
    DATASET_CREATE = "dataset:create"
    DATASET_UPDATE = "dataset:update"
    DATASET_DELETE = "dataset:delete"
    DATASET_PUBLISH = "dataset:publish"
    JOB_CREATE = "job:create"
    JOB_CANCEL = "job:cancel"
    PIPELINE_CREATE = "pipeline:create"
    PIPELINE_EXECUTE = "pipeline:execute"
    MEMBER_MANAGE = "member:manage"


_VIEWER = frozenset({Permission.WORKSPACE_VIEW, Permission.DATASET_READ})
_CONTRIBUTOR = _VIEWER | {Permission.DATASET_CREATE, Permission.JOB_CREATE}
_EDITOR = _CONTRIBUTOR | {Permission.DATASET_UPDATE, Permission.PIPELINE_CREATE}

WORKSPACE_PERMISSIONS: Final = {
    WorkspaceRole.VIEWER: _VIEWER,
    WorkspaceRole.CONTRIBUTOR: _CONTRIBUTOR,
    WorkspaceRole.EDITOR: _EDITOR,
    WorkspaceRole.ADMIN: frozenset(Permission),
}


def has_workspace_permission(role: WorkspaceRole | None, permission: Permission) -> bool:
    if role is None:
        return False
    return permission in WORKSPACE_PERMISSIONS[role]
