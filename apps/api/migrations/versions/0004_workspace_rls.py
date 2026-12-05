"""Apply least-privilege grants and tenant RLS policies.

Revision ID: 0004_workspace_rls
Revises: 0003_workspace_authorization
"""

from alembic import op

revision = "0004_workspace_rls"
down_revision = "0003_workspace_authorization"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        REVOKE ALL PRIVILEGES ON TABLE
            public.users,
            public.workspaces,
            public.workspace_members
        FROM PUBLIC, anon, authenticated
        """
    )
    op.execute("GRANT USAGE ON SCHEMA public TO authenticated")
    op.execute(
        """
        GRANT SELECT ON TABLE
            public.users,
            public.workspaces,
            public.workspace_members
        TO authenticated
        """
    )
    op.execute(
        "GRANT UPDATE (full_name, avatar_url) ON public.users TO authenticated"
    )
    op.execute(
        "GRANT UPDATE (name, timezone, locale) ON public.workspaces TO authenticated"
    )

    for table_name in ("users", "workspaces", "workspace_members"):
        op.execute(f"ALTER TABLE public.{table_name} FORCE ROW LEVEL SECURITY")

    op.execute(
        """
        CREATE POLICY users_select_self
        ON public.users
        FOR SELECT
        TO authenticated
        USING (id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY users_update_self
        ON public.users
        FOR UPDATE
        TO authenticated
        USING (id = auth.uid())
        WITH CHECK (id = auth.uid())
        """
    )
    op.execute(
        """
        CREATE POLICY workspaces_select_member
        ON public.workspaces
        FOR SELECT
        TO authenticated
        USING (public.is_workspace_member(id))
        """
    )
    op.execute(
        """
        CREATE POLICY workspaces_update_owner_admin
        ON public.workspaces
        FOR UPDATE
        TO authenticated
        USING (
            public.has_workspace_role(id, ARRAY['owner', 'admin']::text[])
        )
        WITH CHECK (
            public.has_workspace_role(id, ARRAY['owner', 'admin']::text[])
        )
        """
    )
    op.execute(
        """
        CREATE POLICY workspace_members_select_self_or_admin
        ON public.workspace_members
        FOR SELECT
        TO authenticated
        USING (
            user_id = auth.uid()
            OR public.has_workspace_role(
                workspace_id, ARRAY['owner', 'admin']::text[]
            )
        )
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP POLICY IF EXISTS workspace_members_select_self_or_admin "
        "ON public.workspace_members"
    )
    op.execute(
        "DROP POLICY IF EXISTS workspaces_update_owner_admin ON public.workspaces"
    )
    op.execute(
        "DROP POLICY IF EXISTS workspaces_select_member ON public.workspaces"
    )
    op.execute("DROP POLICY IF EXISTS users_update_self ON public.users")
    op.execute("DROP POLICY IF EXISTS users_select_self ON public.users")

    for table_name in ("users", "workspaces", "workspace_members"):
        op.execute(f"ALTER TABLE public.{table_name} NO FORCE ROW LEVEL SECURITY")

    op.execute(
        "REVOKE SELECT, UPDATE ON TABLE public.users FROM authenticated"
    )
    op.execute(
        "REVOKE SELECT, UPDATE ON TABLE public.workspaces FROM authenticated"
    )
    op.execute(
        "REVOKE SELECT ON TABLE public.workspace_members FROM authenticated"
    )
