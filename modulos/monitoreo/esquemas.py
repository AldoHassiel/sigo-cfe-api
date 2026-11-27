from datetime import datetime
from typing import Any

from sqlmodel import Field, SQLModel

from modulos.monitoreo.modelo import Nivel, TipoEvento


class EventoRespuesta(SQLModel):
    id: int
    fecha: datetime
    tipo: TipoEvento
    nivel: Nivel
    descripcion: str
    detalle: dict[str, Any] | None
    usuario_id: int | None
    usuario_nombre: str | None
    ip: str | None


class PaginaEventos(SQLModel):
    total: int
    pagina: int
    por_pagina: int
    eventos: list[EventoRespuesta]


class ReporteGenerado(SQLModel):
    reporte: str = Field(min_length=1, max_length=100)
    referencia: str | None = Field(default=None, max_length=100)
