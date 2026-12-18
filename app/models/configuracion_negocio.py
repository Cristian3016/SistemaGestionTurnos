from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ConfiguracionNegocio(Base):
    __tablename__ = "configuracion_negocio"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=False,
        default=1,
        server_default="1",
    )

    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    direccion: Mapped[str | None] = mapped_column(String(255))
    telefono: Mapped[str | None] = mapped_column(String(30))
    email: Mapped[str | None] = mapped_column(String(254))

    zona_horaria: Mapped[str] = mapped_column(
        String(100),
        server_default="America/Argentina/Buenos_Aires",
        nullable=False,
    )

    anticipacion_cancelacion_minutos: Mapped[int] = mapped_column(
        server_default="120",
        nullable=False,
    )

    intervalo_reserva_minutos: Mapped[int] = mapped_column(
        server_default="15",
        nullable=False,
    )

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
            "id = 1",
            name="ck_configuracion_negocio_unica",
        ),
        CheckConstraint(
            "anticipacion_cancelacion_minutos >= 0",
            name="ck_configuracion_anticipacion",
        ),
        CheckConstraint(
            "intervalo_reserva_minutos = 15",
            name="ck_configuracion_intervalo",
        ),
    )