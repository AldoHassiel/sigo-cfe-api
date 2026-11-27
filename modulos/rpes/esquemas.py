from typing import Annotated

from pydantic import StringConstraints
from sqlmodel import SQLModel

NombreTrabajador = Annotated[
    str,
    StringConstraints(
        min_length=1, max_length=150, strip_whitespace=True, to_upper=True
    ),
]


class RpeNombre(SQLModel):
    nombre: NombreTrabajador


class RpeRespuesta(SQLModel):
    rpe: str
    nombre: str | None = None
