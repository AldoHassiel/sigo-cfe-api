from fastapi import HTTPException, status
from sqlmodel import Session, select

from modulos.auth.esquemas import TokenRespuesta
from modulos.usuarios.esquemas import (
    CambioContrasena,
    CambioCorreo,
    CambioNombre,
    UsuarioRespuesta,
)
from modulos.usuarios.modelo import Usuario
from nucleo.config import config
from nucleo.seguridad import (
    crear_token,
    generar_hash,
    necesita_rehash,
    verificar_contrasena,
)


def autenticar(session: Session, correo: str, contrasena: str) -> Usuario | None:
    consulta = select(Usuario).where(Usuario.correo == correo.lower())
    usuario = session.exec(consulta).first()

    if usuario is None or not usuario.activo:
        return None

    if not verificar_contrasena(contrasena, usuario.pwd_hash):
        return None

    if necesita_rehash(usuario.pwd_hash):
        usuario.pwd_hash = generar_hash(contrasena)
        session.add(usuario)
        session.commit()
        session.refresh(usuario)

    return usuario


def emitir_token(usuario: Usuario) -> TokenRespuesta:
    if usuario.id is None:
        raise ValueError("El usuario no tiene id")

    return TokenRespuesta(
        access_token=crear_token(usuario.id),
        expira_en=config.jwt_minutos_expiracion * 60,
        usuario=UsuarioRespuesta.model_validate(usuario, from_attributes=True),
    )


def _validar_contrasena_actual(usuario: Usuario, contrasena: str) -> None:
    if not verificar_contrasena(contrasena, usuario.pwd_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual es incorrecta",
        )


def cambiar_contrasena(
    session: Session, usuario: Usuario, datos: CambioContrasena
) -> None:
    _validar_contrasena_actual(usuario, datos.contrasena_actual)

    usuario.pwd_hash = generar_hash(datos.contrasena_nueva)
    usuario.debe_cambiar_contrasena = False
    session.add(usuario)
    session.commit()


def cambiar_correo(session: Session, usuario: Usuario, datos: CambioCorreo) -> Usuario:
    _validar_contrasena_actual(usuario, datos.contrasena_actual)

    correo_nuevo = str(datos.correo_nuevo).lower()

    if correo_nuevo == usuario.correo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo nuevo debe de ser distinto al actual",
        )

    ocupado = session.exec(select(Usuario).where(Usuario.correo == correo_nuevo)).first()
    if ocupado is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese correo ya está registrado",
        )

    usuario.correo = correo_nuevo
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario


def cambiar_nombre(session: Session, usuario: Usuario, datos: CambioNombre) -> Usuario:
    usuario.nombre = datos.nombre
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario
