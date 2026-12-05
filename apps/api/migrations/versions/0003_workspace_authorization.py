"""Add server-side workspace membership and role checks.

Revision ID: 0003_workspace_authorization
Revises: 0002_workspace_onboarding
"""

from alembic import op

revision = "0003_workspace_authorization"
down_revision = "0002_workspace_onboarding"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.is_workspace_member(p_workspace_id uuid)
        RETURNS boolean
        LANGUAGE sql
        STABLE
        SECURITY DEFINER
        SET search_path = public
        AS $function$
            SELECT EXISTS (
                SELECT 1
                FROM public.workspace_members AS wm
                JOIN public.workspaces AS w ON w.id = wm.workspace_id
                WHERE wm.workspace_id = p_workspace_id
                  AND wm.user_id = auth.uid()
                  AND wm.status = 'active'
                  AND w.status = 'active'
            )
        $function$
        """
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.has_workspace_role(
            p_workspace_id uuid,
            p_allowed_roles text[]
        )
        RETURNS boolean
        LANGUAGE sql
        STABLE
        SECURITY DEFINER
        SET search_path = public
        AS $function$
            SELECT EXISTS (
                SELECT 1
                FROM public.workspace_members AS wm
                JOIN public.workspaces AS w ON w.id = wm.workspace_id
                WHERE wm.workspace_id = p_workspace_id
                  AND wm.user_id = auth.uid()
                  AND wm.status = 'active'
                  AND w.status = 'active'
                  AND wm.role = ANY(p_allowed_roles)
            )
        $function$
        """
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.get_workspace_access(p_workspace_id uuid)
        RETURNS TABLE (id uuid, name text, slug text, role text)
        LANGUAGE sql
        STABLE
        SECURITY DEFINER
        SET search_path = public
        AS $function$
            SELECT w.id, w.name::text, w.slug::text, wm.role::text
            FROM public.workspace_members AS wm
            JOIN public.workspaces AS w ON w.id = wm.workspace_id
            WHERE wm.workspace_id = p_workspace_id
              AND wm.user_id = auth.uid()
              AND wm.status = 'active'
              AND w.status = 'active'
        $function$
        """
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.list_workspace_members(p_workspace_id uuid)
        RETURNS TABLE (
            user_id uuid,
            email text,
            full_name text,
            role text,
            status text,
            joined_at timestamptz
        )
        LANGUAGE plpgsql
        SECURITY DEFINER
        SET search_path = public
        AS $function$
        BEGIN
            IF NOT public.has_workspace_role(
                p_workspace_id, ARRAY['owner', 'admin']::text[]
            ) THEN
                RAISE EXCEPTION 'Workspace administrator access required'
                    USING ERRCODE = '42501';
            END IF;

            RETURN QUERY
            SELECT
                u.id,
                u.email,
                u.full_name,
                wm.role::text,
                wm.status::text,
                wm.joined_at
            FROM public.workspace_members AS wm
            JOIN public.users AS u ON u.id = wm.user_id
            WHERE wm.workspace_id = p_workspace_id
            ORDER BY wm.created_at ASC;
        END;
        $function$
        """
    )

    for signature in (
        "public.is_workspace_member(uuid)",
        "public.has_workspace_role(uuid, text[])",
        "public.get_workspace_access(uuid)",
        "public.list_workspace_members(uuid)",
    ):
        op.execute(f"REVOKE ALL ON FUNCTION {signature} FROM PUBLIC")

    op.execute(
        "GRANT EXECUTE ON FUNCTION public.is_workspace_member(uuid) TO authenticated"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION public.has_workspace_role(uuid, text[]) TO authenticated"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION public.get_workspace_access(uuid) TO authenticated"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION public.list_workspace_members(uuid) TO authenticated"
    )


def downgrade() -> None:
    op.execute("DROP FUNCTION IF EXISTS public.list_workspace_members(uuid)")
    op.execute("DROP FUNCTION IF EXISTS public.get_workspace_access(uuid)")
    op.execute("DROP FUNCTION IF EXISTS public.has_workspace_role(uuid, text[])")
    op.execute("DROP FUNCTION IF EXISTS public.is_workspace_member(uuid)")
