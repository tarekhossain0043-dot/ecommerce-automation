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
                    SELECT relname, relrowsecurity
                    FROM pg_class
                    WHERE relnamespace = 'public'::regnamespace
                      AND relname IN ('users', 'workspaces', 'workspace_members')
                    """
                )
            ).all()

        assert {name for name, enabled in rows if enabled} == expected_tables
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
