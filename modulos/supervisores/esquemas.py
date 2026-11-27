from typing import Annotated

from pydantic import EmailStr, StringConstraints
from sqlmodel import SQLModel

NombreSupervisor = Annotated[
    str,
    StringConstraints(
        min_length=1, max_length=150, strip_whitespace=True, to_upper=True
    ),
]
Contrasena = Annotated[str, StringConstraints(min_length=8, max_length=128)]


class SupervisorCrear(SQLModel):
    nombre: NombreSupervisor
    correo: EmailStr
    contrasena: Contrasena


class SupervisorRespuesta(SQLModel):
    """Nunca incluye pwd_hash: el hash no debe salir de la API."""

    id: int
    nombre: str
    correo: str
