from fastapi import APIRouter, status

from dependencias import SessionDep
from modulos.supervisores.esquemas import SupervisorCrear, SupervisorRespuesta
from modulos.supervisores.servicio import consultar_supervisores, crear_supervisor
from nucleo.respuestas import RespuestaAPI

ruta = APIRouter(
    prefix="/supervisores",
    tags=["Supervisores"],
    responses={
        422: {"model": RespuestaAPI[None]},
        500: {"model": RespuestaAPI[None]},
    },
)

RespuestaSupervisores = RespuestaAPI[list[SupervisorRespuesta]]
RespuestaSupervisor = RespuestaAPI[SupervisorRespuesta]


@ruta.get("/", response_model=RespuestaSupervisores)
def obtener_supervisores(session: SessionDep) -> RespuestaSupervisores:
    supervisores = consultar_supervisores(session)

    return RespuestaSupervisores.model_validate(
        {
            "exito": True,
            "mensaje": "Supervisores obtenidos correctamente",
            "datos": [
                SupervisorRespuesta.model_validate(s, from_attributes=True)
                for s in supervisores
            ],
        }
    )


@ruta.post(
    "/", response_model=RespuestaSupervisor, status_code=status.HTTP_201_CREATED
)
def registrar_supervisor(
    datos: SupervisorCrear, session: SessionDep
) -> RespuestaSupervisor:
    supervisor = crear_supervisor(session, datos)

    return RespuestaSupervisor.model_validate(
        {
            "exito": True,
            "mensaje": "Supervisor registrado correctamente",
            "datos": SupervisorRespuesta.model_validate(
                supervisor, from_attributes=True
            ),
        }
    )
