from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import Column, DateTime
from sqlmodel import Field, SQLModel


class Rol(StrEnum):
    ADMIN = "admin"
    SUPERVISOR = "supervisor"


class Usuario(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    correo: str = Field(unique=True, index=True)
    pwd_hash: str
    rol: Rol = Field(default=Rol.SUPERVISOR, index=True)
    es_admin: bool = False
    activo: bool = True
    debe_cambiar_contrasena: bool = False
    creado_en: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    eliminado_en: datetime | None = Field(
        default=None, sa_column=Column(DateTime(timezone=True), nullable=True)
    )

    @property
    def tiene_permisos_admin(self) -> bool:
        return self.rol == Rol.ADMIN or self.es_admin
