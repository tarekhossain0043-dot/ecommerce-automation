import os
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, text

DATABASE_URL = os.getenv("DATABASE_URL")
pytestmark = pytest.mark.skipif(
    not DATABASE_URL,
    reason="DATABASE_URL is required for PostgreSQL migration integration tests",
)


def test_identity_and_workspace_tables_have_rls_enabled() -> None:
    assert DATABASE_URL is not None
    engine = create_engine(DATABASE_URL)
    try:
        inspector = inspect(engine)
        expected_tables = {"users", "workspaces", "workspace_members"}
        assert expected_tables.issubset(set(inspector.get_table_names(schema="public")))

        with engine.connect() as connection:
            rows = connection.execute(
                text(
                    """
                    SELECT relname, relrowsecurity, relforcerowsecurity
                    FROM pg_class
                    WHERE relnamespace = 'public'::regnamespace
                      AND relname IN ('users', 'workspaces', 'workspace_members')
                    """
                )
            ).all()

        assert {name for name, enabled, _forced in rows if enabled} == expected_tables
        assert {name for name, _enabled, forced in rows if forced} == expected_tables
    finally:
        engine.dispose()


def test_auth_user_trigger_creates_profile() -> None:
    assert DATABASE_URL is not None
    user_id = uuid4()
    engine = create_engine(DATABASE_URL)
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    INSERT INTO auth.users (id, email, raw_user_meta_data)
                    VALUES (:id, :email, CAST(:metadata AS jsonb))
                    """
                ),
                {
                    "id": user_id,
                    "email": "migration-test@example.com",
                    "metadata": '{"full_name":"Migration Test"}',
                },
            )
            profile = connection.execute(
                text("SELECT email, full_name FROM public.users WHERE id = :id"),
                {"id": user_id},
            ).one()

            assert profile.email == "migration-test@example.com"
            assert profile.full_name == "Migration Test"

            connection.execute(
                text("DELETE FROM auth.users WHERE id = :id"),
                {"id": user_id},
            )
    finally:
        engine.dispose()


def test_workspace_rpcs_create_owner_and_list_membership() -> None:
    assert DATABASE_URL is not None
    user_id = uuid4()
    engine = create_engine(DATABASE_URL)
    workspace_id = None
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """
                    INSERT INTO auth.users (id, email, raw_user_meta_data)
                    VALUES (:id, :email, CAST(:metadata AS jsonb))
                    """
                ),
                {
                    "id": user_id,
                    "email": "workspace-owner@example.com",
                    "metadata": '{"full_name":"Workspace Owner"}',
                },
            )

        try:
            with engine.begin() as connection:
                connection.execute(text("SET LOCAL ROLE authenticated"))
                connection.execute(
                    text("SELECT set_config('request.jwt.claim.sub', :user_id, true)"),
                    {"user_id": str(user_id)},
                )
                created = connection.execute(
                    text(
                        """
                        SELECT id, name, slug, role
                        FROM public.create_workspace(
                            :name, :slug, :timezone, :locale
                        )
                        """
                    ),
                    {
                        "name": "Workspace RPC Test",
                        "slug": f"workspace-rpc-{str(user_id)[:8]}",
                        "timezone": "Asia/Dhaka",
                        "locale": "en",
                    },
                ).one()
                access = connection.execute(
                    text("SELECT id, name, slug, role FROM public.get_workspace_access(:id)"),
                    {"id": created.id},
                ).one()
                listed = connection.execute(
                    text("SELECT id, role FROM public.list_my_workspaces()")
                ).all()
                member_rows = connection.execute(
                    text("SELECT user_id, role FROM public.list_workspace_members(:id)"),
                    {"id": created.id},
                ).all()

                workspace_id = created.id
                assert created.name == "Workspace RPC Test"
                assert created.role == "owner"
                assert access.id == created.id and access.role == "owner"
                assert any(row.id == created.id and row.role == "owner" for row in listed)
                assert len(member_rows) == 1 and member_rows[0].role == "owner"
        finally:
            with engine.begin() as connection:
                if workspace_id is not None:
                    connection.execute(
                        text("DELETE FROM public.workspaces WHERE id = :id"),
                        {"id": workspace_id},
                    )
                connection.execute(
                    text("DELETE FROM auth.users WHERE id = :id"),
                    {"id": user_id},
                )
    finally:
        engine.dispose()
