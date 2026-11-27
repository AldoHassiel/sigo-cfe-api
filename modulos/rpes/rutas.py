from typing import Annotated

from fastapi import APIRouter, Path, Request

from dependencias import SessionDep
from modulos.rpes.esquemas import RpeNombre, RpeRespuesta
from modulos.rpes.servicio import guardar_nombre, normalizar_rpe, obtener_nombre
from modulos.monitoreo.modelo import TipoEvento
from modulos.monitoreo.servicio import registrar_evento
from nucleo.respuestas import RespuestaAPI

ruta = APIRouter(
    prefix="/rpes",
    tags=["RPE"],
    responses={
        422: {"model": RespuestaAPI[None]},
        500: {"model": RespuestaAPI[None]},
    },
)

RespuestaRpe = RespuestaAPI[RpeRespuesta]
ClaveRpe = Annotated[str, Path(min_length=1, max_length=20)]


@ruta.get("/{rpe}", response_model=RespuestaRpe)
def obtener_rpe(rpe: ClaveRpe, session: SessionDep) -> RespuestaRpe:
    nombre = obtener_nombre(session, rpe)

    return RespuestaRpe.model_validate(
        {
            "exito": True,
            "mensaje": "RPE consultado correctamente"
            if nombre
            else "El RPE aún no tiene un nombre registrado",
            "datos": {"rpe": normalizar_rpe(rpe), "nombre": nombre},
        }
    )


@ruta.put("/{rpe}", response_model=RespuestaRpe)
def actualizar_rpe(
    rpe: ClaveRpe, datos: RpeNombre, session: SessionDep, request: Request
) -> RespuestaRpe:
    registro = guardar_nombre(session, rpe, datos.nombre)

    registrar_evento(
        TipoEvento.RPE_ACTUALIZADO,
        f"Guardó el nombre {registro.nombre} para el RPE {registro.rpe}",
        detalle={"rpe": registro.rpe, "nombre": registro.nombre},
        request=request,
    )

    return RespuestaRpe.model_validate(
        {
            "exito": True,
            "mensaje": "Nombre del RPE guardado correctamente",
            "datos": {"rpe": registro.rpe, "nombre": registro.nombre},
        }
    )
