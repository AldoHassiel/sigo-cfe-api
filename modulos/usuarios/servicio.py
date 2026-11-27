from collections.abc import Sequence

from sqlmodel import Session, col, select

from modulos.usuarios.esquemas import SupervisorCrear
from modulos.usuarios.modelo import Rol, Usuario
from nucleo.seguridad import generar_hash


def consultar_supervisores(session: Session) -> Sequence[Usuario]:
    consulta = (
        select(Usuario)
        .where(Usuario.rol == Rol.SUPERVISOR)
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
