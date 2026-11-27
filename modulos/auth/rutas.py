from fastapi import APIRouter, HTTPException, Request, status

from dependencias import SessionDep, UsuarioActualDep, UsuarioSesionDep
from modulos.auth.esquemas import LoginEntrada, TokenRespuesta
from modulos.auth.servicio import (
    autenticar,
    cambiar_contrasena,
    cambiar_correo,
    cambiar_nombre,
    emitir_token,
)
from modulos.monitoreo.modelo import Nivel, TipoEvento
from modulos.monitoreo.servicio import registrar_evento
from modulos.usuarios.esquemas import (
    CambioContrasena,
    CambioCorreo,
    CambioNombre,
    UsuarioRespuesta,
)
from nucleo.respuestas import RespuestaAPI

ruta = APIRouter(
    prefix="/auth",
    tags=["Autenticación"],
    responses={
        401: {"model": RespuestaAPI[None]},
        422: {"model": RespuestaAPI[None]},
        500: {"model": RespuestaAPI[None]},
    },
)

RespuestaToken = RespuestaAPI[TokenRespuesta]
RespuestaUsuario = RespuestaAPI[UsuarioRespuesta]
RespuestaVacia = RespuestaAPI[None]


@ruta.post("/login", response_model=RespuestaToken)
def iniciar_sesion(
    datos: LoginEntrada, session: SessionDep, request: Request
) -> RespuestaToken:
    usuario = autenticar(session, datos.correo, datos.contrasena)

    if usuario is None:
        correo = str(datos.correo).lower()
        registrar_evento(
            TipoEvento.LOGIN_FALLIDO,
            f"Intento fallido de inicio de sesión con {correo}",
            nivel=Nivel.ADVERTENCIA,
            detalle={"correo": correo},
            request=request,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
        )

    registrar_evento(
        TipoEvento.LOGIN_EXITOSO,
        "Inició sesión",
        usuario_id=usuario.id,
        request=request,
    )
    return RespuestaToken(
        exito=True,
        mensaje="Sesión iniciada correctamente",
        datos=emitir_token(usuario),
    )


@ruta.get("/yo", response_model=RespuestaUsuario)
def obtener_usuario_sesion(usuario: UsuarioSesionDep) -> RespuestaUsuario:
    return RespuestaUsuario(
        exito=True,
        mensaje="Usuario de la sesión",
        datos=UsuarioRespuesta.model_validate(usuario, from_attributes=True),
    )


@ruta.put("/contrasena", response_model=RespuestaVacia)
def actualizar_contrasena(
    datos: CambioContrasena,
    usuario: UsuarioSesionDep,
    session: SessionDep,
    request: Request,
) -> RespuestaVacia:
    era_temporal = usuario.debe_cambiar_contrasena
    cambiar_contrasena(session, usuario, datos)

    registrar_evento(
        TipoEvento.CONTRASENA_CAMBIADA,
        "Cambió su contraseña temporal" if era_temporal else "Cambió su contraseña",
        usuario_id=usuario.id,
        detalle={"era_temporal": era_temporal},
        request=request,
    )
    return RespuestaVacia(exito=True, mensaje="Contraseña actualizada correctamente")


@ruta.put("/correo", response_model=RespuestaUsuario)
def actualizar_correo(
    datos: CambioCorreo,
    usuario: UsuarioActualDep,
    session: SessionDep,
    request: Request,
) -> RespuestaUsuario:
    anterior = usuario.correo
    actualizado = cambiar_correo(session, usuario, datos)

    registrar_evento(
        TipoEvento.CORREO_CAMBIADO,
        f"Cambió su correo de {anterior} a {actualizado.correo}",
        usuario_id=usuario.id,
        detalle={"anterior": anterior, "nuevo": actualizado.correo},
        request=request,
    )
    return RespuestaUsuario(
        exito=True,
        mensaje="Correo actualizado correctamente",
        datos=UsuarioRespuesta.model_validate(actualizado, from_attributes=True),
    )


@ruta.put("/nombre", response_model=RespuestaUsuario)
def actualizar_nombre(
    datos: CambioNombre,
    usuario: UsuarioActualDep,
    session: SessionDep,
    request: Request,
) -> RespuestaUsuario:
    anterior = usuario.nombre
    actualizado = cambiar_nombre(session, usuario, datos)

    registrar_evento(
        TipoEvento.NOMBRE_CAMBIADO,
        f"Cambió su nombre de {anterior} a {actualizado.nombre}",
        usuario_id=usuario.id,
        detalle={"anterior": anterior, "nuevo": actualizado.nombre},
        request=request,
    )
    return RespuestaUsuario(
        exito=True,
        mensaje="Nombre actualizado correctamente",
        datos=UsuarioRespuesta.model_validate(actualizado, from_attributes=True),
    )
