# ruff: noqa: F401
from sqlmodel import Field, SQLModel

from .areas.modelo import Area
from .rpes.modelo import Rpe
from .sellos.modelo import Sello
from .usuarios.modelo import Usuario
from .monitoreo.modelo import Evento


