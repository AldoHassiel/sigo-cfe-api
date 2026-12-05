from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class TipoEvento(StrEnum):
    LOGIN_EXITOSO = "login_exitoso"
    LOGIN_FALLIDO = "login_fallido"
    CONTRASENA_CAMBIADA = "contrasena_cambiada"
    CORREO_CAMBIADO = "correo_cambiado"
    NOMBRE_CAMBIADO = "nombre_cambiado"
    SUPERVISOR_CREADO = "supervisor_creado"
    SUPERVISOR_ELIMINADO = "supervisor_eliminado"
    ADMIN_OTORGADO = "admin_otorgado"
    ADMIN_RETIRADO = "admin_retirado"
    IMPORTACION_SELLOS = "importacion_sellos"
    IMPORTACION_MEDIDORES = "importacion_medidores"
    IMPORTACION_HORAS_EXTRAS = "importacion_horas_extras"
    IMPORTACION_FALLIDA = "importacion_fallida"
    RPE_ACTUALIZADO = "rpe_actualizado"
    REPORTE_GENERADO = "reporte_generado"
    ACCESO_DENEGADO = "acceso_denegado"
    ERROR = "error"


class Nivel(StrEnum):
    INFO = "info"
    ADVERTENCIA = "advertencia"
    ERROR = "error"


class Evento(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    fecha: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False, index=True),
    )
    tipo: TipoEvento = Field(sa_column=Column(String(40), nullable=False, index=True))
    nivel: Nivel = Field(
        default=Nivel.INFO,
        sa_column=Column(String(15), nullable=False, index=True),
    )
    usuario_id: int | None = Field(default=None, foreign_key="usuario.id", index=True)
    descripcion: str
    detalle: dict[str, Any] | None = Field(default=None, sa_column=Column(JSONB))
    ip: str | None = None
