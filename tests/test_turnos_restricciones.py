from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, insert, update
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.database.session import database_url
from app.models import Cliente, EstadoTurno, Profesional, Servicio, Turno, Usuario


INICIO = datetime(2030, 1, 10, 9, 0, tzinfo=UTC)


@pytest.fixture
def connection():
    assert settings.postgres_test_db != settings.postgres_db

    engine = create_engine(
        database_url.set(database=settings.postgres_test_db)
    )

    try:
        with engine.connect() as conn:
            transaction = conn.begin()

            try:
                yield conn
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def crear_usuario(connection):
    return connection.execute(
        insert(Usuario).values(
            nombre="Usuario",
            apellido="Prueba",
            email=f"{uuid4().hex}@example.com",
            password_hash="hash_de_prueba",
        ).returning(Usuario.id)
    ).scalar_one()


@pytest.fixture
def datos(connection):
    usuario_1 = crear_usuario(connection)
    usuario_2 = crear_usuario(connection)

    profesional_1 = connection.execute(
        insert(Profesional).values(usuario_id=usuario_1)
        .returning(Profesional.id)
    ).scalar_one()

    profesional_2 = connection.execute(
        insert(Profesional).values(usuario_id=usuario_2)
        .returning(Profesional.id)
    ).scalar_one()

    cliente_1 = connection.execute(
        insert(Cliente).values(nombre="Cliente", apellido="Uno")
        .returning(Cliente.id)
    ).scalar_one()

    cliente_2 = connection.execute(
        insert(Cliente).values(nombre="Cliente", apellido="Dos")
        .returning(Cliente.id)
    ).scalar_one()

    servicio = connection.execute(
        insert(Servicio).values(
            nombre=f"Servicio {uuid4().hex}",
            duracion_minutos=30,
        ).returning(Servicio.id)
    ).scalar_one()

    return {
        "usuario": usuario_1,
        "profesional_1": profesional_1,
        "profesional_2": profesional_2,
        "cliente_1": cliente_1,
        "cliente_2": cliente_2,
        "servicio": servicio,
    }


def crear_turno(connection, datos, cliente, profesional, inicio):
    return connection.execute(
        insert(Turno).values(
            cliente_id=cliente,
            profesional_id=profesional,
            servicio_id=datos["servicio"],
            inicio=inicio,
            fin=inicio + timedelta(minutes=30),
            estado=EstadoTurno.PENDIENTE,
            creado_por_id=datos["usuario"],
        ).returning(Turno.id)
    ).scalar_one()


def test_profesional_no_puede_tener_turnos_superpuestos(connection, datos):
    crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO,
    )

    with pytest.raises(IntegrityError) as error:
        with connection.begin_nested():
            crear_turno(
                connection,
                datos,
                datos["cliente_2"],
                datos["profesional_1"],
                INICIO + timedelta(minutes=15),
            )

    assert (
        error.value.orig.diag.constraint_name
        == "ex_turnos_profesional_superposicion"
    )


def test_cliente_no_puede_tener_turnos_superpuestos(connection, datos):
    crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO,
    )

    with pytest.raises(IntegrityError) as error:
        with connection.begin_nested():
            crear_turno(
                connection,
                datos,
                datos["cliente_1"],
                datos["profesional_2"],
                INICIO + timedelta(minutes=15),
            )

    assert (
        error.value.orig.diag.constraint_name
        == "ex_turnos_cliente_superposicion"
    )


@pytest.mark.parametrize("minutos", [30, 420])
def test_permite_turnos_sin_superposicion(connection, datos, minutos):
    primero = crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO,
    )

    segundo = crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO + timedelta(minutes=minutos),
    )

    assert primero != segundo


def test_turno_cancelado_libera_horario(connection, datos):
    turno_id = crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO,
    )

    connection.execute(
        update(Turno)
        .where(Turno.id == turno_id)
        .values(
            estado=EstadoTurno.CANCELADO,
            cancelado_por_id=datos["usuario"],
            cancelado_en=datetime.now(UTC),
            motivo_cancelacion="Cancelación de prueba",
        )
    )

    nuevo_turno_id = crear_turno(
        connection,
        datos,
        datos["cliente_1"],
        datos["profesional_1"],
        INICIO,
    )

    assert nuevo_turno_id != turno_id