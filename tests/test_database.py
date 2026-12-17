import pytest
from sqlalchemy import create_engine, inspect, text

import app.models
from app.core.config import settings
from app.database.base import Base
from app.database.session import database_url


@pytest.fixture(scope="module")
def test_engine():
    assert settings.postgres_test_db != settings.postgres_db

    engine = create_engine(
        database_url.set(database=settings.postgres_test_db),
        pool_pre_ping=True,
    )

    yield engine

    engine.dispose()


def test_database_connection(test_engine):
    with test_engine.connect() as connection:
        database = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        assert database == settings.postgres_test_db


def test_database_tables(test_engine):
    tables = set(inspect(test_engine).get_table_names(schema="public"))
    expected = set(Base.metadata.tables)

    assert expected.issubset(tables)
    assert "alembic_version" in tables


def test_exclusion_constraints(test_engine):
    with test_engine.connect() as connection:
        constraints = connection.execute(
            text(
                "SELECT conname FROM pg_constraint "
                "WHERE conrelid = 'public.turnos'::regclass "
                "AND contype = 'x'"
            )
        ).scalars().all()

        assert "ex_turnos_cliente_superposicion" in constraints
        assert "ex_turnos_profesional_superposicion" in constraints