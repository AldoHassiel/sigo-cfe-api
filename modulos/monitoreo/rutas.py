from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Query, Request, status

from dependencias import SessionDep, UsuarioActualDep
from modulos.monitoreo.esquemas import PaginaEventos, ReporteGenerado
from modulos.monitoreo.modelo import Nivel, TipoEvento
from modulos.monitoreo.servicio import consultar_eventos, registrar_evento
from nucleo.respuestas import RespuestaAPI

RESPUESTAS = {
    422: {"model": RespuestaAPI[None]},
    500: {"model": RespuestaAPI[None]},
}

ruta = APIRouter(prefix="/monitoreo", tags=["Monitoreo"], responses=RESPUESTAS)

ruta_registro = APIRouter(
    prefix="/monitoreo", tags=["Monitoreo"], responses=RESPUESTAS
)

RespuestaEventos = RespuestaAPI[PaginaEventos]
RespuestaTipos = RespuestaAPI[list[TipoEvento]]
RespuestaVacia = RespuestaAPI[None]


@ruta.get("/eventos", response_model=RespuestaEventos)
def obtener_eventos(
    session: SessionDep,
    tipo: TipoEvento | None = None,
    nivel: Nivel | None = None,
    usuario_id: int | None = None,
    desde: Annotated[
        datetime | None, Query(description="ISO 8601, ej. 2026-11-01T00:00:00-06:00")
    ] = None,
    hasta: Annotated[datetime | None, Query(description="ISO 8601")] = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    por_pagina: Annotated[int, Query(ge=1, le=200)] = 50,
) -> RespuestaEventos:
    datos = consultar_eventos(
        session,
        tipo=tipo,
        nivel=nivel,
        usuario_id=usuario_id,
        desde=desde,
        hasta=hasta,
        pagina=pagina,
        por_pagina=por_pagina,
    )

    return RespuestaEventos(
        exito=True, mensaje="Eventos obtenidos correctamente", datos=datos
    )


@ruta.get("/tipos", response_model=RespuestaTipos)
def obtener_tipos() -> RespuestaTipos:
    return RespuestaTipos(
        exito=True, mensaje="Tipos de evento", datos=list(TipoEvento)
    )


@ruta_registro.post(
    "/reportes", response_model=RespuestaVacia, status_code=status.HTTP_201_CREATED
)
def registrar_reporte(
    datos: ReporteGenerado, usuario: UsuarioActualDep, request: Request
) -> RespuestaVacia:
    descripcion = f"Generó el reporte {datos.reporte}"
    if datos.referencia:
        descripcion += f" ({datos.referencia})"

    registrar_evento(
        TipoEvento.REPORTE_GENERADO,
        descripcion,
        usuario_id=usuario.id,
        detalle={"reporte": datos.reporte, "referencia": datos.referencia},
        request=request,
    )

    return RespuestaVacia(exito=True, mensaje="Reporte registrado")
