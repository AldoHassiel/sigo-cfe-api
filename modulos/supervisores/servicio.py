from collections.abc import Sequence

from sqlmodel import Session, col, select

from modulos.supervisores.esquemas import SupervisorCrear
from modulos.supervisores.modelo import Supervisor
from nucleo.seguridad import generar_hash


def consultar_supervisores(session: Session) -> Sequence[Supervisor]:
    consulta = select(Supervisor).order_by(col(Supervisor.nombre))
    return session.exec(consulta).all()


def crear_supervisor(session: Session, datos: SupervisorCrear) -> Supervisor:
    supervisor = Supervisor(
        nombre=datos.nombre,
        correo=str(datos.correo).lower(),
        pwd_hash=generar_hash(datos.contrasena),
    )

    session.add(supervisor)
    session.commit()
    session.refresh(supervisor)
    return supervisor
