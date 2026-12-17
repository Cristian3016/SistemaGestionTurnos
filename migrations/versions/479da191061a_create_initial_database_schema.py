from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "479da191061a"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "configuracion_negocio",
        sa.Column("id", sa.Integer(), server_default="1", autoincrement=False, nullable=False),
        sa.Column("nombre", sa.String(length=150), nullable=False),
        sa.Column("direccion", sa.String(length=255), nullable=True),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("email", sa.String(length=254), nullable=True),
        sa.Column("zona_horaria", sa.String(length=100), server_default="America/Argentina/Buenos_Aires", nullable=False),
        sa.Column("anticipacion_cancelacion_minutos", sa.Integer(), server_default="120", nullable=False),
        sa.Column("intervalo_reserva_minutos", sa.Integer(), server_default="15", nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("anticipacion_cancelacion_minutos >= 0", name="ck_configuracion_anticipacion"),
        sa.CheckConstraint("id = 1", name="ck_configuracion_negocio_unica"),
        sa.CheckConstraint("intervalo_reserva_minutos = 15", name="ck_configuracion_intervalo"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "permisos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.String(length=80), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("descripcion", sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("codigo"),
    )

    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=50), nullable=False),
        sa.Column("descripcion", sa.String(length=255), nullable=True),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )

    op.create_table(
        "servicios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("descripcion", sa.String(length=500), nullable=True),
        sa.Column("duracion_minutos", sa.Integer(), nullable=False),
        sa.Column("precio", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("duracion_minutos > 0 AND MOD(duracion_minutos, 15) = 0", name="ck_servicios_duracion"),
        sa.CheckConstraint("precio IS NULL OR precio >= 0", name="ck_servicios_precio"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )

    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("apellido", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("email = lower(email)", name="ck_usuarios_email_minusculas"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )

    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=True),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("apellido", sa.String(length=100), nullable=False),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("email", sa.String(length=254), nullable=True),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("usuario_id"),
    )

    op.create_table(
        "profesionales",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("especialidad", sa.String(length=150), nullable=True),
        sa.Column("descripcion", sa.String(length=500), nullable=True),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("usuario_id"),
    )

    op.create_table(
        "roles_permisos",
        sa.Column("rol_id", sa.Integer(), nullable=False),
        sa.Column("permiso_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["permiso_id"], ["permisos.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["rol_id"], ["roles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("rol_id", "permiso_id"),
    )

    op.create_table(
        "sesiones",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("familia_id", sa.Uuid(), nullable=False),
        sa.Column("refresh_token_hash", sa.String(length=64), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revocado_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("refresh_token_hash"),
    )

    op.create_index(
        op.f("ix_sesiones_familia_id"),
        "sesiones",
        ["familia_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_sesiones_usuario_id"),
        "sesiones",
        ["usuario_id"],
        unique=False,
    )

    op.create_table(
        "usuarios_roles",
        sa.Column("usuario_id", sa.Integer(), nullable=False),
        sa.Column("rol_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["rol_id"], ["roles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("usuario_id", "rol_id"),
    )

    op.create_table(
        "ausencias_profesionales",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("profesional_id", sa.Integer(), nullable=False),
        sa.Column("inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column("motivo", sa.String(length=500), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint("fin > inicio", name="ck_ausencias_intervalo"),
        sa.ForeignKeyConstraint(["profesional_id"], ["profesionales.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_ausencias_profesionales_profesional_id"),
        "ausencias_profesionales",
        ["profesional_id"],
        unique=False,
    )

    op.create_table(
        "horarios_profesionales",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("profesional_id", sa.Integer(), nullable=False),
        sa.Column("dia_semana", sa.Integer(), nullable=False),
        sa.Column("hora_inicio", sa.Time(), nullable=False),
        sa.Column("hora_fin", sa.Time(), nullable=False),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.CheckConstraint(
            "MOD(EXTRACT(MINUTE FROM hora_inicio), 15) = 0 "
            "AND MOD(EXTRACT(MINUTE FROM hora_fin), 15) = 0 "
            "AND EXTRACT(SECOND FROM hora_inicio) = 0 "
            "AND EXTRACT(SECOND FROM hora_fin) = 0",
            name="ck_horarios_intervalo_15",
        ),
        sa.CheckConstraint("dia_semana BETWEEN 0 AND 6", name="ck_horarios_dia_semana"),
        sa.CheckConstraint("hora_fin > hora_inicio", name="ck_horarios_intervalo"),
        sa.ForeignKeyConstraint(["profesional_id"], ["profesionales.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "profesional_id",
            "dia_semana",
            "hora_inicio",
            "hora_fin",
            name="uq_horarios_profesional_intervalo",
        ),
    )

    op.create_index(
        op.f("ix_horarios_profesionales_profesional_id"),
        "horarios_profesionales",
        ["profesional_id"],
        unique=False,
    )

    op.create_table(
        "profesionales_servicios",
        sa.Column("profesional_id", sa.Integer(), nullable=False),
        sa.Column("servicio_id", sa.Integer(), nullable=False),
        sa.Column("activo", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.ForeignKeyConstraint(["profesional_id"], ["profesionales.id"]),
        sa.ForeignKeyConstraint(["servicio_id"], ["servicios.id"]),
        sa.PrimaryKeyConstraint("profesional_id", "servicio_id"),
    )

    op.create_table(
        "turnos",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("profesional_id", sa.Integer(), nullable=False),
        sa.Column("servicio_id", sa.Integer(), nullable=False),
        sa.Column("inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "periodo",
            postgresql.TSTZRANGE(),
            sa.Computed("tstzrange(inicio, fin, '[)')", persisted=True),
            nullable=False,
        ),
        sa.Column(
            "estado",
            sa.Enum(
                "pendiente",
                "confirmado",
                "en_atencion",
                "completado",
                "cancelado",
                "ausente",
                name="ck_turnos_estado",
                native_enum=False,
                create_constraint=True,
            ),
            server_default="pendiente",
            nullable=False,
        ),
        sa.Column("precio", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("observaciones", sa.String(length=500), nullable=True),
        sa.Column("creado_por_id", sa.Integer(), nullable=False),
        sa.Column("cancelado_por_id", sa.Integer(), nullable=True),
        sa.Column("cancelado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("motivo_cancelacion", sa.String(length=500), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        postgresql.ExcludeConstraint(
            (sa.column("cliente_id"), "="),
            (sa.column("periodo"), "&&"),
            where=sa.text("estado <> 'cancelado'"),
            using="gist",
            name="ex_turnos_cliente_superposicion",
        ),
        postgresql.ExcludeConstraint(
            (sa.column("profesional_id"), "="),
            (sa.column("periodo"), "&&"),
            where=sa.text("estado <> 'cancelado'"),
            using="gist",
            name="ex_turnos_profesional_superposicion",
        ),
        sa.CheckConstraint(
            "(estado = 'cancelado' AND cancelado_por_id IS NOT NULL "
            "AND cancelado_en IS NOT NULL "
            "AND motivo_cancelacion IS NOT NULL) "
            "OR (estado <> 'cancelado' AND cancelado_por_id IS NULL "
            "AND cancelado_en IS NULL "
            "AND motivo_cancelacion IS NULL)",
            name="ck_turnos_cancelacion",
        ),
        sa.CheckConstraint(
            "MOD(EXTRACT(EPOCH FROM inicio), 900) = 0 "
            "AND MOD(EXTRACT(EPOCH FROM fin), 900) = 0",
            name="ck_turnos_intervalo_15",
        ),
        sa.CheckConstraint("fin > inicio", name="ck_turnos_intervalo"),
        sa.CheckConstraint("precio IS NULL OR precio >= 0", name="ck_turnos_precio"),
        sa.ForeignKeyConstraint(["cancelado_por_id"], ["usuarios.id"]),
        sa.ForeignKeyConstraint(["cliente_id"], ["clientes.id"]),
        sa.ForeignKeyConstraint(["creado_por_id"], ["usuarios.id"]),
        sa.ForeignKeyConstraint(["profesional_id"], ["profesionales.id"]),
        sa.ForeignKeyConstraint(["servicio_id"], ["servicios.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_turnos_cliente_id"),
        "turnos",
        ["cliente_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_turnos_profesional_id"),
        "turnos",
        ["profesional_id"],
        unique=False,
    )

    op.create_index(
        op.f("ix_turnos_servicio_id"),
        "turnos",
        ["servicio_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_turnos_servicio_id"), table_name="turnos")
    op.drop_index(op.f("ix_turnos_profesional_id"), table_name="turnos")
    op.drop_index(op.f("ix_turnos_cliente_id"), table_name="turnos")
    op.drop_table("turnos")
    op.drop_table("profesionales_servicios")
    op.drop_index(op.f("ix_horarios_profesionales_profesional_id"), table_name="horarios_profesionales")
    op.drop_table("horarios_profesionales")
    op.drop_index(op.f("ix_ausencias_profesionales_profesional_id"), table_name="ausencias_profesionales")
    op.drop_table("ausencias_profesionales")
    op.drop_table("usuarios_roles")
    op.drop_index(op.f("ix_sesiones_usuario_id"), table_name="sesiones")
    op.drop_index(op.f("ix_sesiones_familia_id"), table_name="sesiones")
    op.drop_table("sesiones")
    op.drop_table("roles_permisos")
    op.drop_table("profesionales")
    op.drop_table("clientes")
    op.drop_table("usuarios")
    op.drop_table("servicios")
    op.drop_table("roles")
    op.drop_table("permisos")
    op.drop_table("configuracion_negocio")