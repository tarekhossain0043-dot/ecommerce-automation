"""Create user profiles, workspaces, and memberships.

Revision ID: 0001_identity_workspaces
Revises:
"""

from alembic import op

revision = "0001_identity_workspaces"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE public.users (
            id uuid PRIMARY KEY REFERENCES auth.users (id) ON DELETE CASCADE,
            email text,
            full_name text,
            avatar_url text,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now()
        )
        """
    )
    op.execute(
        """
        CREATE TABLE public.workspaces (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name varchar(120) NOT NULL,
            slug varchar(80) NOT NULL UNIQUE,
            status varchar(20) NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'suspended', 'archived')),
            timezone varchar(64) NOT NULL DEFAULT 'UTC',
            locale varchar(16) NOT NULL DEFAULT 'en',
            created_by uuid NOT NULL REFERENCES public.users (id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT workspaces_name_not_blank CHECK (length(trim(name)) > 0),
            CONSTRAINT workspaces_slug_format
                CHECK (slug = lower(slug) AND slug ~ '^[a-z0-9]+(?:-[a-z0-9]+)*$')
        )
        """
    )
    op.execute(
        """
        CREATE TABLE public.workspace_members (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            workspace_id uuid NOT NULL
                REFERENCES public.workspaces (id) ON DELETE CASCADE,
            user_id uuid NOT NULL REFERENCES public.users (id) ON DELETE CASCADE,
            role varchar(20) NOT NULL
                CHECK (role IN ('owner', 'admin', 'agent', 'analyst')),
            status varchar(20) NOT NULL DEFAULT 'active'
                CHECK (status IN ('active', 'invited', 'suspended')),
            invited_by uuid REFERENCES public.users (id) ON DELETE SET NULL,
            joined_at timestamptz,
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            CONSTRAINT workspace_members_workspace_user_unique
                UNIQUE (workspace_id, user_id)
        )
        """
    )
    op.execute(
        "CREATE INDEX workspaces_created_by_idx ON public.workspaces (created_by)"
    )
    op.execute(
        "CREATE INDEX workspace_members_user_status_idx "
        "ON public.workspace_members (user_id, status)"
    )
    op.execute(
        "CREATE INDEX workspace_members_workspace_role_idx "
        "ON public.workspace_members (workspace_id, role, status)"
    )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.set_updated_at()
        RETURNS trigger
        LANGUAGE plpgsql
        AS $function$
        BEGIN
            NEW.updated_at = now();
            RETURN NEW;
        END;
        $function$
        """
    )
    for table_name in ("users", "workspaces", "workspace_members"):
        op.execute(
            f"CREATE TRIGGER {table_name}_set_updated_at "
            f"BEFORE UPDATE ON public.{table_name} "
            "FOR EACH ROW EXECUTE FUNCTION public.set_updated_at()"
        )
    op.execute(
        """
        CREATE OR REPLACE FUNCTION public.handle_new_auth_user()
        RETURNS trigger
        LANGUAGE plpgsql
        SECURITY DEFINER
        SET search_path = public
        AS $function$
        BEGIN
            INSERT INTO public.users (id, email, full_name, avatar_url)
            VALUES (
                NEW.id,
                NEW.email,
                NEW.raw_user_meta_data ->> 'full_name',
                NEW.raw_user_meta_data ->> 'avatar_url'
            )
            ON CONFLICT (id) DO UPDATE
            SET email = EXCLUDED.email,
                full_name = COALESCE(EXCLUDED.full_name, public.users.full_name),
                avatar_url = COALESCE(EXCLUDED.avatar_url, public.users.avatar_url);
            RETURN NEW;
        END;
        $function$
        """
    )
    op.execute(
        """
        CREATE TRIGGER on_auth_user_created
        AFTER INSERT OR UPDATE OF email, raw_user_meta_data ON auth.users
        FOR EACH ROW EXECUTE FUNCTION public.handle_new_auth_user()
        """
    )
    # Enable RLS immediately. Policies are added in the tenant-security milestone.
    for table_name in ("users", "workspaces", "workspace_members"):
        op.execute(f"ALTER TABLE public.{table_name} ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users")
    op.execute("DROP FUNCTION IF EXISTS public.handle_new_auth_user()")
    for table_name in ("workspace_members", "workspaces", "users"):
        op.execute(f"DROP TRIGGER IF EXISTS {table_name}_set_updated_at ON public.{table_name}")
    op.execute("DROP FUNCTION IF EXISTS public.set_updated_at()")
    op.execute("DROP TABLE IF EXISTS public.workspace_members")
    op.execute("DROP TABLE IF EXISTS public.workspaces")
    op.execute("DROP TABLE IF EXISTS public.users")
