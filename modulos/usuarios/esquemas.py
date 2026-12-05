from datetime import datetime
from typing import Annotated, Self

from pydantic import EmailStr, StringConstraints, model_validator
from sqlmodel import Field, SQLModel

from modulos.usuarios.modelo import Rol

NombreUsuario = Annotated[
    str,
    StringConstraints(
        min_length=1, max_length=150, strip_whitespace=True, to_upper=True
    ),
]
Contrasena = Annotated[str, StringConstraints(min_length=8, max_length=128)]


class SupervisorCrear(SQLModel):
    nombre: NombreUsuario
    correo: EmailStr
    contrasena: Contrasena


class UsuarioRespuesta(SQLModel):
    id: int
    nombre: str
    correo: str
    rol: Rol
    es_admin: bool
    activo: bool
    debe_cambiar_contrasena: bool
    creado_en: datetime

    @model_validator(mode="after")
    def admin_por_rol(self) -> Self:
        if self.rol == Rol.ADMIN:
            self.es_admin = True
        return self


class CambioAdmin(SQLModel):
    es_admin: bool


class CambioContrasena(SQLModel):
    contrasena_actual: str = Field(max_length=128)
    contrasena_nueva: Contrasena

    @model_validator(mode="after")
    def validar_distinta(self) -> Self:
        if self.contrasena_actual == self.contrasena_nueva:
            raise ValueError("La contraseña nueva debe de ser distinta a la actual")
        return self


class CambioCorreo(SQLModel):
    correo_nuevo: EmailStr
    contrasena_actual: str = Field(max_length=128)


class CambioNombre(SQLModel):
    nombre: NombreUsuario
