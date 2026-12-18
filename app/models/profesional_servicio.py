from sqlalchemy import Boolean, ForeignKey, true
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ProfesionalServicio(Base):
    __tablename__ = "profesionales_servicios"

    profesional_id: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id"),
        primary_key=True,
    )
    servicio_id: Mapped[int] = mapped_column(
        ForeignKey("servicios.id"),
        primary_key=True,
    )
    activo: Mapped[bool] = mapped_column(
        Boolean,
        server_default=true(),
        nullable=False,
    )