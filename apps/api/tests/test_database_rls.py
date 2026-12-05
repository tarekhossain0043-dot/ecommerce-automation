import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

DATABASE_URL = os.getenv("DATABASE_URL")
pytestmark = pytest.mark.skipif(
    not DATABASE_URL,
    reason="DATABASE_URL is required for PostgreSQL RLS integration tests",
)


def set_authenticated_user(connection, user_id: str) -> None:
    connection.execute(text("SET LOCAL ROLE authenticated"))
    connection.execute(
        text("SELECT set_config('request.jwt.claim.sub', :user_id, true)"),
        {"user_id": user_id},
    )


def test_rls_isolates_workspace_reads_and_role_scoped_writes() -> None:
    assert DATABASE_URL is not None
    engine = create_engine(DATABASE_URL)
    owner_id = uuid4()
    agent_id = uuid4()
    owner_workspace_id = uuid4()
    other_workspace_id = uuid4()

    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    INSERT INTO auth.users (id, email, raw_user_meta_data)
                    VALUES
                      (:owner_id, 'rls-owner@example.com', '{"full_name":"RLS Owner"}'),
                      (:agent_id, 'rls-agent@example.com', '{"full_name":"RLS Agent"}')
                    """
                ),
                {"owner_id": owner_id, "agent_id": agent_id},
            )
            connection.execute(
                text(
                    """
                    INSERT INTO public.workspaces (id, name, slug, created_by)
                    VALUES
                      (:owner_workspace, 'Owner Workspace', :owner_slug, :owner_id),
                      (:other_workspace, 'Other Workspace', :other_slug, :agent_id)
                    """
                ),
                {
                    "owner_workspace": owner_workspace_id,
                    "other_workspace": other_workspace_id,
                    "owner_slug": f"rls-owner-{str(owner_id)[:8]}",
                    "other_slug": f"rls-agent-{str(agent_id)[:8]}",
                    "owner_id": owner_id,
                    "agent_id": agent_id,
                },
            )
            connection.execute(
                text(
                    """
                    INSERT INTO public.workspace_members
                        (workspace_id, user_id, role, status, joined_at)
                    VALUES
                        (:owner_workspace, :owner_id, 'owner', 'active', now()),
                        (:owner_workspace, :agent_id, 'agent', 'active', now()),
                        (:other_workspace, :agent_id, 'owner', 'active', now())
                    """
                ),
                {
                    "owner_workspace": owner_workspace_id,
                    "other_workspace": other_workspace_id,
                    "owner_id": owner_id,
                    "agent_id": agent_id,
                },
            )

        with engine.begin() as connection:
            set_authenticated_user(connection, str(owner_id))
            visible_workspaces = {
                row.id
                for row in connection.execute(
                    text("SELECT id FROM public.workspaces")
                ).all()
            }
            visible_profiles = {
                row.id
                for row in connection.execute(text("SELECT id FROM public.users")).all()
            }
            visible_memberships = {
                (row.workspace_id, row.user_id)
                for row in connection.execute(
                    text("SELECT workspace_id, user_id FROM public.workspace_members")
                ).all()
            }

            assert visible_workspaces == {owner_workspace_id}
            assert visible_profiles == {owner_id}
            own_profile_update = connection.execute(
                text("UPDATE public.users SET full_name = 'Owner Profile' WHERE id = :id"),
                {"id": owner_id},
            )
            cross_profile_update = connection.execute(
                text("UPDATE public.users SET full_name = 'Not Allowed' WHERE id = :id"),
                {"id": agent_id},
            )
            assert own_profile_update.rowcount == 1
            assert cross_profile_update.rowcount == 0
            assert visible_memberships == {
                (owner_workspace_id, owner_id),
                (owner_workspace_id, agent_id),
            }

            own_update = connection.execute(
                text("UPDATE public.workspaces SET name = 'Owner Updated' WHERE id = :id"),
                {"id": owner_workspace_id},
            )
            cross_workspace_update = connection.execute(
                text("UPDATE public.workspaces SET name = 'Not Allowed' WHERE id = :id"),
                {"id": other_workspace_id},
            )
            assert own_update.rowcount == 1
            assert cross_workspace_update.rowcount == 0

        with engine.begin() as connection:
            set_authenticated_user(connection, str(agent_id))
            visible_workspaces = {
                row.id
                for row in connection.execute(
                    text("SELECT id FROM public.workspaces")
                ).all()
            }
            visible_memberships = {
                (row.workspace_id, row.user_id)
                for row in connection.execute(
                    text("SELECT workspace_id, user_id FROM public.workspace_members")
                ).all()
            }

            assert visible_workspaces == {owner_workspace_id, other_workspace_id}
            assert visible_memberships == {
                (owner_workspace_id, agent_id),
                (other_workspace_id, agent_id),
            }

            agent_update = connection.execute(
                text("UPDATE public.workspaces SET name = 'Agent Cannot Edit' WHERE id = :id"),
                {"id": owner_workspace_id},
            )
            owner_update = connection.execute(
                text("UPDATE public.workspaces SET name = 'Agent Owns This' WHERE id = :id"),
                {"id": other_workspace_id},
            )
            assert agent_update.rowcount == 0
            assert owner_update.rowcount == 1

        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                set_authenticated_user(connection, str(owner_id))
                with pytest.raises(DBAPIError):
                    connection.execute(
                        text(
                            """
                            INSERT INTO public.workspace_members
                                (workspace_id, user_id, role, status)
                            VALUES (:workspace_id, :user_id, 'admin', 'active')
                            """
                        ),
                        {
                            "workspace_id": owner_workspace_id,
                            "user_id": uuid4(),
                        },
                    )
            finally:
                transaction.rollback()
    finally:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "DELETE FROM public.workspaces WHERE id IN (:owner_id, :other_id)"
                ),
                {"owner_id": owner_workspace_id, "other_id": other_workspace_id},
            )
            connection.execute(
                text("DELETE FROM auth.users WHERE id IN (:owner_id, :agent_id)"),
                {"owner_id": owner_id, "agent_id": agent_id},
            )
        engine.dispose()
