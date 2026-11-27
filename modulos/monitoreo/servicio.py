import logging
from datetime import datetime
from typing import Any

from fastapi import Request
from sqlmodel import Session, col, func, select

from modulos.monitoreo.esquemas import EventoRespuesta, PaginaEventos
from modulos.monitoreo.modelo import Evento, Nivel, TipoEvento
from modulos.usuarios.modelo import Usuario
from nucleo.db import engine

logger = logging.getLogger(__name__)


def _ip(request: Request | None) -> str | None:
    if request is None:
        return None
    reenviada = request.headers.get("x-forwarded-for")
    if reenviada:
        return reenviada.split(",")[0].strip()[:64]
    return request.client.host if request.client else None


def registrar_evento(
    tipo: TipoEvento,
    descripcion: str,
    *,
    usuario_id: int | None = None,
    nivel: Nivel = Nivel.INFO,
    detalle: dict[str, Any] | None = None,
    request: Request | None = None,
) -> None:
    if usuario_id is None and request is not None:
        usuario_id = getattr(request.state, "usuario_id", None)

    try:
        with Session(engine) as session:
            session.add(
                Evento(
                    tipo=tipo,
                    nivel=nivel,
                    usuario_id=usuario_id,
                    descripcion=descripcion[:500],
                    detalle=detalle,
                    ip=_ip(request),
                )
            )
            session.commit()
    except Exception:
        logger.exception("No se pudo registrar el evento %s", tipo)


def consultar_eventos(
    session: Session,
    *,
    tipo: TipoEvento | None = None,
    nivel: Nivel | None = None,
    usuario_id: int | None = None,
    desde: datetime | None = None,
    hasta: datetime | None = None,
    pagina: int = 1,
    por_pagina: int = 50,
) -> PaginaEventos:
    condiciones = []
    if tipo is not None:
        condiciones.append(col(Evento.tipo) == tipo)
    if nivel is not None:
        condiciones.append(col(Evento.nivel) == nivel)
    if usuario_id is not None:
        condiciones.append(col(Evento.usuario_id) == usuario_id)
    if desde is not None:
        condiciones.append(col(Evento.fecha) >= desde)
    if hasta is not None:
        condiciones.append(col(Evento.fecha) <= hasta)

    total = session.exec(
        select(func.count()).select_from(Evento).where(*condiciones)
    ).one()

    consulta = (
        select(Evento, Usuario.nombre)
        .outerjoin(Usuario, col(Evento.usuario_id) == col(Usuario.id))
        .where(*condiciones)
        .order_by(col(Evento.fecha).desc(), col(Evento.id).desc())
        .offset((pagina - 1) * por_pagina)
        .limit(por_pagina)
    )

    eventos = [
        EventoRespuesta.model_validate(
            {**evento.model_dump(), "usuario_nombre": nombre}
        )
        for evento, nombre in session.exec(consulta).all()
    ]

    return PaginaEventos(
        total=total, pagina=pagina, por_pagina=por_pagina, eventos=eventos
    )
