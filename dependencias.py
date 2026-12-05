from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from modulos.monitoreo.modelo import Nivel, TipoEvento
from modulos.monitoreo.servicio import registrar_evento
from modulos.usuarios.modelo import Usuario
from nucleo.db import Session, obtener_session
from nucleo.seguridad import decodificar_token

SessionDep = Annotated[Session, Depends(obtener_session)]

esquema_bearer = HTTPBearer(auto_error=False)
CredencialesDep = Annotated[
    HTTPAuthorizationCredentials | None, Depends(esquema_bearer)
]


def _no_autenticado(mensaje: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=mensaje,
        headers={"WWW-Authenticate": "Bearer"},
    )


def obtener_usuario_sesion(
    request: Request, credenciales: CredencialesDep, session: SessionDep
) -> Usuario:
    if credenciales is None:
        raise _no_autenticado("No has iniciado sesión")

    payload = decodificar_token(credenciales.credentials)

    try:
        usuario_id = int(payload["sub"])
    except KeyError, ValueError:
        raise _no_autenticado("Token inválido") from None

    usuario = session.get(Usuario, usuario_id)

    if usuario is None or not usuario.activo:
        raise _no_autenticado("El usuario no existe o está desactivado")

    request.state.usuario_id = usuario.id
    return usuario


UsuarioSesionDep = Annotated[Usuario, Depends(obtener_usuario_sesion)]


def obtener_usuario_actual(usuario: UsuarioSesionDep) -> Usuario:
    if usuario.debe_cambiar_contrasena:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Debes cambiar tu contraseña antes de continuar",
        )
    return usuario


UsuarioActualDep = Annotated[Usuario, Depends(obtener_usuario_actual)]


def requerir_admin(request: Request, usuario: UsuarioActualDep) -> Usuario:
    if not usuario.tiene_permisos_admin:
        registrar_evento(
            TipoEvento.ACCESO_DENEGADO,
            f"Intentó entrar a {request.method} {request.url.path} sin ser admin",
            usuario_id=usuario.id,
            nivel=Nivel.ADVERTENCIA,
            detalle={"metodo": request.method, "ruta": request.url.path},
            request=request,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para esta acción",
        )
    return usuario


AdminDep = Annotated[Usuario, Depends(requerir_admin)]
