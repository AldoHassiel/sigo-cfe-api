from sqlmodel import Session

from modulos.rpes.modelo import Rpe


def normalizar_rpe(rpe: str) -> str:
    return rpe.strip().upper()


def obtener_nombre(session: Session, rpe: str) -> str | None:
    registro = session.get(Rpe, normalizar_rpe(rpe))
    return registro.nombre if registro else None


def guardar_nombre(session: Session, rpe: str, nombre: str) -> Rpe:
    """Crea el RPE con su nombre o, si ya existe, solo actualiza el nombre."""
    clave = normalizar_rpe(rpe)
    registro = session.get(Rpe, clave)

    if registro is None:
        registro = Rpe(rpe=clave, nombre=nombre)
        session.add(registro)
    else:
        registro.nombre = nombre

    session.commit()
    session.refresh(registro)
    return registro
