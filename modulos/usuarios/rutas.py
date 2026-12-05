from fastapi import APIRouter, Request, status

from dependencias import AdminDep, SessionDep
from modulos.monitoreo.modelo import TipoEvento
from modulos.monitoreo.servicio import registrar_evento
from modulos.usuarios.esquemas import CambioAdmin, SupervisorCrear, UsuarioRespuesta
from modulos.usuarios.servicio import (
    cambiar_admin,
    consultar_supervisores,
    crear_usuario,
    eliminar_supervisor,
)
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
RespuestaVacia = RespuestaAPI[None]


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


@ruta.patch(
    "/{supervisor_id}/admin",
    response_model=RespuestaSupervisor,
    responses={
        403: {"model": RespuestaAPI[None]},
        404: {"model": RespuestaAPI[None]},
        409: {"model": RespuestaAPI[None]},
    },
)
def actualizar_admin(
    supervisor_id: int,
    datos: CambioAdmin,
    session: SessionDep,
    admin: AdminDep,
    request: Request,
) -> RespuestaSupervisor:
    supervisor = cambiar_admin(session, supervisor_id, datos.es_admin, admin)

    if supervisor.es_admin:
        tipo = TipoEvento.ADMIN_OTORGADO
        descripcion = f"Hizo administrador a {supervisor.nombre} ({supervisor.correo})"
        mensaje = "El supervisor ahora es administrador"
    else:
        tipo = TipoEvento.ADMIN_RETIRADO
        descripcion = (
            f"Quitó el administrador a {supervisor.nombre} ({supervisor.correo})"
        )
        mensaje = "El supervisor ya no es administrador"

    registrar_evento(
        tipo,
        descripcion,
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
            "mensaje": mensaje,
            "datos": UsuarioRespuesta.model_validate(
                supervisor, from_attributes=True
            ),
        }
    )


@ruta.delete(
    "/{supervisor_id}",
    response_model=RespuestaVacia,
    responses={
        403: {"model": RespuestaAPI[None]},
        404: {"model": RespuestaAPI[None]},
        409: {"model": RespuestaAPI[None]},
    },
)
def borrar_supervisor(
    supervisor_id: int, session: SessionDep, admin: AdminDep, request: Request
) -> RespuestaVacia:
    supervisor = eliminar_supervisor(session, supervisor_id, admin)

    registrar_evento(
        TipoEvento.SUPERVISOR_ELIMINADO,
        f"Eliminó al supervisor {supervisor.nombre} ({supervisor.correo})",
        usuario_id=admin.id,
        detalle={
            "supervisor_id": supervisor.id,
            "nombre": supervisor.nombre,
            "correo": supervisor.correo,
        },
        request=request,
    )

    return RespuestaVacia(
        exito=True, mensaje="Supervisor eliminado correctamente", datos=None
    )
