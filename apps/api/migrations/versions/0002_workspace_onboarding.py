"""Add authenticated workspace onboarding RPCs.

Revision ID: 0002_workspace_onboarding
Revises: 0001_identity_workspaces
"""

from alembic import op

revision = "0002_workspace_onboarding"
down_revision = "0001_identity_workspaces"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.list_my_workspaces()
        RETURNS TABLE (
            id uuid,
            name text,
            slug text,
            status text,
            timezone text,
            locale text,
            role text
        )
        LANGUAGE sql
        STABLE
        SECURITY DEFINER
        SET search_path = public
        AS $function$
            SELECT
                w.id,
                w.name::text,
                w.slug::text,
                w.status::text,
                w.timezone::text,
                w.locale::text,
                wm.role::text
            FROM public.workspace_members AS wm
            JOIN public.workspaces AS w ON w.id = wm.workspace_id
            WHERE wm.user_id = auth.uid()
              AND wm.status = 'active'
              AND w.status = 'active'
            ORDER BY w.created_at ASC
        $function$
        """
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.create_workspace(
            p_name text,
            p_slug text,
            p_timezone text DEFAULT 'UTC',
            p_locale text DEFAULT 'en'
        )
        RETURNS TABLE (id uuid, name text, slug text, role text)
        LANGUAGE plpgsql
        SECURITY DEFINER
        SET search_path = public
        AS $function$
        DECLARE
            v_user_id uuid := auth.uid();
            v_workspace_id uuid;
            v_name text := trim(p_name);
            v_slug text := lower(trim(p_slug));
        BEGIN
            IF v_user_id IS NULL THEN
                RAISE EXCEPTION 'Authentication required' USING ERRCODE = '28000';
            END IF;

            IF v_name IS NULL OR length(v_name) < 2 OR length(v_name) > 120 THEN
                RAISE EXCEPTION 'Workspace name must contain 2 to 120 characters'
                    USING ERRCODE = '22023';
            END IF;

            IF v_slug IS NULL OR v_slug !~ '^[a-z0-9]+(?:-[a-z0-9]+)*$'
               OR length(v_slug) > 80 THEN
                RAISE EXCEPTION 'Workspace slug is invalid' USING ERRCODE = '22023';
            END IF;

            INSERT INTO public.users (id)
            VALUES (v_user_id)
            ON CONFLICT ON CONSTRAINT users_pkey DO NOTHING;

            INSERT INTO public.workspaces (
                name, slug, timezone, locale, created_by
            )
            VALUES (
                v_name,
                v_slug,
                COALESCE(NULLIF(trim(p_timezone), ''), 'UTC'),
                COALESCE(NULLIF(trim(p_locale), ''), 'en'),
                v_user_id
            )
            RETURNING workspaces.id INTO v_workspace_id;

            INSERT INTO public.workspace_members (
                workspace_id, user_id, role, status, joined_at
            )
            VALUES (v_workspace_id, v_user_id, 'owner', 'active', now());

            RETURN QUERY
            SELECT w.id, w.name::text, w.slug::text, wm.role::text
            FROM public.workspaces AS w
            JOIN public.workspace_members AS wm ON wm.workspace_id = w.id
            WHERE w.id = v_workspace_id AND wm.user_id = v_user_id;
        END;
        $function$
        """
    )
    op.execute(
        "REVOKE ALL ON FUNCTION public.list_my_workspaces() FROM PUBLIC"
    )
    op.execute(
        "REVOKE ALL ON FUNCTION public.create_workspace(text, text, text, text) FROM PUBLIC"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION public.list_my_workspaces() TO authenticated"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION public.create_workspace(text, text, text, text) "
        "TO authenticated"
    )


def downgrade() -> None:
    op.execute("DROP FUNCTION IF EXISTS public.create_workspace(text, text, text, text)")
    op.execute("DROP FUNCTION IF EXISTS public.list_my_workspaces()")
