from datetime import time

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Time, UniqueConstraint, true
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class HorarioProfesional(Base):
    __tablename__ = "horarios_profesionales"

    id: Mapped[int] = mapped_column(primary_key=True)
    profesional_id: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id"),
        nullable=False,
        index=True,
    )
    dia_semana: Mapped[int] = mapped_column(nullable=False)
    hora_inicio: Mapped[time] = mapped_column(Time, nullable=False)
    hora_fin: Mapped[time] = mapped_column(Time, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, server_default=true(), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "dia_semana BETWEEN 0 AND 6",
            name="ck_horarios_dia_semana",
        ),
        CheckConstraint(
            "hora_fin > hora_inicio",
            name="ck_horarios_intervalo",
        ),
        CheckConstraint(
            "MOD(EXTRACT(MINUTE FROM hora_inicio), 15) = 0 "
            "AND MOD(EXTRACT(MINUTE FROM hora_fin), 15) = 0 "
            "AND EXTRACT(SECOND FROM hora_inicio) = 0 "
            "AND EXTRACT(SECOND FROM hora_fin) = 0",
            name="ck_horarios_intervalo_15",
        ),
        UniqueConstraint(
            "profesional_id",
            "dia_semana",
            "hora_inicio",
            "hora_fin",
            name="uq_horarios_profesional_intervalo",
        ),
    )