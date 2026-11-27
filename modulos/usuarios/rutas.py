from fastapi import APIRouter, Request, status

from dependencias import AdminDep, SessionDep
from modulos.monitoreo.modelo import TipoEvento
from modulos.monitoreo.servicio import registrar_evento
from modulos.usuarios.esquemas import SupervisorCrear, UsuarioRespuesta
from modulos.usuarios.servicio import consultar_supervisores, crear_usuario
from nucleo.respuestas import RespuestaAPI

ruta = APIRouter(
    prefix="/supervisores",
    tags=["Supervisores"],
    responses={
        422: {"model": RespuestaAPI[None]},
        500: {"model": RespuestaAPI[None]},
    },
)

RespuestaSupervisores = RespuestaAPI[list[UsuarioRespuesta]]
RespuestaSupervisor = RespuestaAPI[UsuarioRespuesta]


@ruta.get("/", response_model=RespuestaSupervisores)
def obtener_supervisores(session: SessionDep) -> RespuestaSupervisores:
    supervisores = consultar_supervisores(session)

    return RespuestaSupervisores.model_validate(
        {
            "exito": True,
            "mensaje": "Supervisores obtenidos correctamente",
            "datos": [
                UsuarioRespuesta.model_validate(s, from_attributes=True)
                for s in supervisores
            ],
        }
    )


@ruta.post(
    "/",
    response_model=RespuestaSupervisor,
    status_code=status.HTTP_201_CREATED,
    responses={403: {"model": RespuestaAPI[None]}},
)
def registrar_supervisor(
    datos: SupervisorCrear, session: SessionDep, admin: AdminDep, request: Request
) -> RespuestaSupervisor:
    supervisor = crear_usuario(session, datos)

    registrar_evento(
        TipoEvento.SUPERVISOR_CREADO,
        f"Creó al supervisor {supervisor.nombre} ({supervisor.correo})",
        usuario_id=admin.id,
        detalle={
            "supervisor_id": supervisor.id,
            "nombre": supervisor.nombre,
            "correo": supervisor.correo,
        },
        request=request,
    )

    return RespuestaSupervisor.model_validate(
        {
            "exito": True,
            "mensaje": "Supervisor registrado correctamente",
            "datos": UsuarioRespuesta.model_validate(
                supervisor, from_attributes=True
            ),
        }
    )
