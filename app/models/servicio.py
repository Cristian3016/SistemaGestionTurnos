from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, DateTime, Numeric, String, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Servicio(Base):
    __tablename__ = "servicios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String(500))
    duracion_minutos: Mapped[int] = mapped_column(nullable=False)
    precio: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    activo: Mapped[bool] = mapped_column(Boolean, server_default=true(), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "duracion_minutos > 0 AND MOD(duracion_minutos, 15) = 0",
            name="ck_servicios_duracion",
        ),
        CheckConstraint(
            "precio IS NULL OR precio >= 0",
            name="ck_servicios_precio",
        ),
    )