from collections.abc import Sequence
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlmodel import Session, col, select

from modulos.usuarios.esquemas import SupervisorCrear
from modulos.usuarios.modelo import Rol, Usuario
from nucleo.seguridad import generar_hash


def consultar_supervisores(session: Session) -> Sequence[Usuario]:
    consulta = (
        select(Usuario)
        .where(Usuario.rol == Rol.SUPERVISOR)
        .where(col(Usuario.eliminado_en).is_(None))
        .order_by(col(Usuario.nombre))
    )
    return session.exec(consulta).all()


def crear_usuario(
    session: Session,
    datos: SupervisorCrear,
    rol: Rol = Rol.SUPERVISOR,
    debe_cambiar_contrasena: bool = True,
) -> Usuario:
    usuario = Usuario(
        nombre=datos.nombre,
        correo=str(datos.correo).lower(),
        pwd_hash=generar_hash(datos.contrasena),
        rol=rol,
        debe_cambiar_contrasena=debe_cambiar_contrasena,
    )

    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    return usuario


def _obtener_supervisor(session: Session, supervisor_id: int) -> Usuario:
    supervisor = session.get(Usuario, supervisor_id)

    if (
        supervisor is None
        or supervisor.rol != Rol.SUPERVISOR
        or supervisor.eliminado_en is not None
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El supervisor no existe",
        )

    return supervisor


def cambiar_admin(
    session: Session, supervisor_id: int, es_admin: bool, solicitante: Usuario
) -> Usuario:
    supervisor = _obtener_supervisor(session, supervisor_id)

    if supervisor.id == solicitante.id and not es_admin:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No puedes quitarte el administrador a ti mismo",
        )

    supervisor.es_admin = es_admin
    session.add(supervisor)
    session.commit()
    session.refresh(supervisor)
    return supervisor


def eliminar_supervisor(
    session: Session, supervisor_id: int, solicitante: Usuario
) -> Usuario:
    supervisor = _obtener_supervisor(session, supervisor_id)

    if supervisor.id == solicitante.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No puedes eliminarte a ti mismo",
        )

    eliminado = supervisor.model_copy()

    supervisor.correo = f"eliminado-{supervisor.id}-{supervisor.correo}"
    supervisor.activo = False
    supervisor.es_admin = False
    supervisor.eliminado_en = datetime.now(UTC)
    session.add(supervisor)
    session.commit()
    return eliminado
