import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import create_engine, insert, text
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.config import settings
from app.core.permissions import Permission, has_workspace_permission
from app.models import (
    Organization,
    OrganizationMember,
    OrganizationRole,
    RefreshToken,
    User,
    Workspace,
    WorkspaceMember,
    WorkspaceRole,
)


class TenantMembershipTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = create_engine(settings.database_url.set(drivername="postgresql+psycopg"))
        cls.addClassCleanup(engine.dispose)
        cls.engine = engine

    def setUp(self):
        self.session = Session(self.engine)
        self.addCleanup(self.session.close)
        suffix = uuid4().hex
        self.user = User(
            username=suffix,
            email=f"{suffix}@example.test",
            hashed_password="test-hash",
        )
        self.first_org = Organization(name="First team", slug=f"first-{suffix}", creator=self.user)
        self.second_org = Organization(name="Second team", slug=f"second-{suffix}", creator=self.user)
        self.workspace = Workspace(
            name="Analysis", slug="analysis", organization=self.first_org, creator=self.user
        )
        self.session.add_all([self.second_org, self.workspace])
        self.session.flush()

    def test_workspace_access_requires_membership_in_the_same_organization(self):
        other_membership = OrganizationMember(organization=self.second_org, user=self.user)
        self.session.add(other_membership)
        self.session.flush()

        for organization_id, constraint in (
            (self.first_org.id, "fk_workspace_members_organization_member"),
            (self.second_org.id, "fk_workspace_members_workspace_org"),
        ):
            with self.subTest(constraint=constraint):
                with self.assertRaises(IntegrityError) as error, self.session.begin_nested():
                    self.session.execute(
                        insert(WorkspaceMember).values(
                            workspace_id=self.workspace.id,
                            organization_id=organization_id,
                            user_id=self.user.id,
                        )
                    )
                self.assertEqual(error.exception.orig.diag.constraint_name, constraint)

        membership = OrganizationMember(
            organization=self.first_org, user=self.user, role=OrganizationRole.ADMIN
        )
        self.session.add(membership)
        self.session.flush()

        workspace_membership = WorkspaceMember(workspace=self.workspace, user=self.user)
        self.session.add(workspace_membership)
        self.session.flush()
        self.session.expire_all()
        self.assertEqual(len(self.user.organization_memberships), 2)
        self.assertEqual(self.user.workspace_memberships[0].role, WorkspaceRole.VIEWER)
        self.assertEqual(
            self.session.execute(
                text(
                    "SELECT role::text FROM organization_members "
                    "WHERE organization_id = :organization_id"
                ),
                {"organization_id": self.first_org.id},
            ).scalar_one(),
            "admin",
        )

        with self.assertRaises(IntegrityError), self.session.begin_nested():
            self.session.execute(
                insert(WorkspaceMember).values(
                    workspace_id=self.workspace.id,
                    organization_id=self.first_org.id,
                    user_id=self.user.id,
                )
            )

        self.session.delete(membership)
        self.session.flush()
        self.session.expire_all()
        self.assertEqual(self.workspace.memberships, [])
        self.assertEqual(self.user.organization_memberships, [other_membership])

    def test_refresh_token_replacement_relationship(self):
        family_id = uuid4()
        expires_at = datetime.now(timezone.utc) + timedelta(days=1)
        successor = RefreshToken(
            user=self.user, token_hash=f"{family_id}-new",
            family_id=family_id, expires_at=expires_at,
        )
        previous = RefreshToken(
            user=self.user, token_hash=f"{family_id}-old",
            family_id=family_id, expires_at=expires_at, replaced_by=successor,
        )
        self.session.add(previous)
        self.session.flush()
        self.session.expire_all()
        self.assertEqual(previous.replaced_by, successor)
        self.assertEqual(len(self.user.refresh_tokens), 2)


class WorkspacePermissionTest(unittest.TestCase):
    def test_permission_requires_an_explicit_workspace_role(self):
        self.assertFalse(has_workspace_permission(None, Permission.WORKSPACE_VIEW))
        self.assertTrue(has_workspace_permission(WorkspaceRole.VIEWER, Permission.DATASET_READ))
        self.assertFalse(has_workspace_permission(WorkspaceRole.VIEWER, Permission.DATASET_CREATE))
        self.assertTrue(has_workspace_permission(WorkspaceRole.CONTRIBUTOR, Permission.JOB_CREATE))
        self.assertFalse(has_workspace_permission(WorkspaceRole.CONTRIBUTOR, Permission.DATASET_UPDATE))
        self.assertTrue(has_workspace_permission(WorkspaceRole.EDITOR, Permission.PIPELINE_CREATE))
        self.assertFalse(has_workspace_permission(WorkspaceRole.EDITOR, Permission.DATASET_PUBLISH))
        self.assertTrue(has_workspace_permission(WorkspaceRole.ADMIN, Permission.MEMBER_MANAGE))
