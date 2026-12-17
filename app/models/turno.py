from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    Computed,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ExcludeConstraint, Range, TSTZRANGE
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class EstadoTurno(StrEnum):
    PENDIENTE = "pendiente"
    CONFIRMADO = "confirmado"
    EN_ATENCION = "en_atencion"
    COMPLETADO = "completado"
    CANCELADO = "cancelado"
    AUSENTE = "ausente"


class Turno(Base):
    __tablename__ = "turnos"

    id: Mapped[int] = mapped_column(primary_key=True)

    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id"),
        nullable=False,
        index=True,
    )

    profesional_id: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id"),
        nullable=False,
        index=True,
    )

    servicio_id: Mapped[int] = mapped_column(
        ForeignKey("servicios.id"),
        nullable=False,
        index=True,
    )

    inicio: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    fin: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    periodo: Mapped[Range[datetime]] = mapped_column(
        TSTZRANGE,
        Computed("tstzrange(inicio, fin, '[)')", persisted=True),
        nullable=False,
    )

    estado: Mapped[EstadoTurno] = mapped_column(
        Enum(
            EstadoTurno,
            name="ck_turnos_estado",
            native_enum=False,
            create_constraint=True,
            values_callable=lambda estados: [
                estado.value for estado in estados
            ],
        ),
        default=EstadoTurno.PENDIENTE,
        server_default="pendiente",
        nullable=False,
    )

    precio: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    observaciones: Mapped[str | None] = mapped_column(String(500))

    creado_por_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id"),
        nullable=False,
    )

    cancelado_por_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id")
    )

    cancelado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    motivo_cancelacion: Mapped[str | None] = mapped_column(String(500))

    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "fin > inicio",
            name="ck_turnos_intervalo",
        ),
        CheckConstraint(
            "MOD(EXTRACT(EPOCH FROM inicio), 900) = 0 "
            "AND MOD(EXTRACT(EPOCH FROM fin), 900) = 0",
            name="ck_turnos_intervalo_15",
        ),
        CheckConstraint(
            "precio IS NULL OR precio >= 0",
            name="ck_turnos_precio",
        ),
        CheckConstraint(
            "(estado = 'cancelado' AND cancelado_por_id IS NOT NULL "
            "AND cancelado_en IS NOT NULL "
            "AND motivo_cancelacion IS NOT NULL) "
            "OR (estado <> 'cancelado' AND cancelado_por_id IS NULL "
            "AND cancelado_en IS NULL "
            "AND motivo_cancelacion IS NULL)",
            name="ck_turnos_cancelacion",
        ),
        ExcludeConstraint(
            ("profesional_id", "="),
            ("periodo", "&&"),
            where=text("estado <> 'cancelado'"),
            using="gist",
            name="ex_turnos_profesional_superposicion",
        ),
        ExcludeConstraint(
            ("cliente_id", "="),
            ("periodo", "&&"),
            where=text("estado <> 'cancelado'"),
            using="gist",
            name="ex_turnos_cliente_superposicion",
        ),
    )