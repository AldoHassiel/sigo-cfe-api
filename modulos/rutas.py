from typing import Any

from fastapi import APIRouter, Depends

from dependencias import obtener_usuario_actual, requerir_admin
from nucleo.respuestas import RespuestaAPI

from .areas.rutas import ruta as areas_router
from .auth.rutas import ruta as auth_router
from .horas.rutas import ruta as horas_router
from .medidores.rutas import ruta as medidores_router
from .monitoreo.rutas import ruta as monitoreo_router
from .monitoreo.rutas import ruta_registro as monitoreo_registro_router
from .rpes.rutas import ruta as rpes_router
from .sellos.rutas import ruta as sellos_router
from .usuarios.rutas import ruta as supervisores_router

RESPUESTA_ERROR: dict[str, Any] = {"model": RespuestaAPI[None]}
RESPUESTAS_PROTEGIDAS: dict[int | str, dict[str, Any]] = {
    401: RESPUESTA_ERROR,
    403: RESPUESTA_ERROR,
}

CON_SESION = [Depends(obtener_usuario_actual)]
SOLO_ADMIN = [Depends(requerir_admin)]

api_router = APIRouter()

api_router.include_router(auth_router)

for router in (
    sellos_router,
    horas_router,
    medidores_router,
    areas_router,
    rpes_router,
    supervisores_router,
    monitoreo_registro_router,
):
    api_router.include_router(
        router, dependencies=CON_SESION, responses={401: RESPUESTA_ERROR}
    )

api_router.include_router(
    monitoreo_router, dependencies=SOLO_ADMIN, responses=RESPUESTAS_PROTEGIDAS
)
