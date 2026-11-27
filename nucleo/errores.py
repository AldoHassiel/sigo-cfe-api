from fastapi import FastAPI, Request
from fastapi import HTTPException as FastAPIHTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from psycopg2 import Error as PsycopError
from sqlalchemy.exc import DataError, IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from nucleo.respuestas import RespuestaAPI


class ErrorImportacion(ValueError):
    pass


def respuesta_error(codigo: int, mensaje: str, headers=None) -> JSONResponse:
    contenido = RespuestaAPI[None](exito=False, mensaje=mensaje, datos=None)

    return JSONResponse(
        status_code=codigo, content=contenido.model_dump(mode="json"), headers=headers
    )


async def _registrar_en_bitacora(request: Request, tipo, nivel, descripcion, detalle):
    from modulos.monitoreo.servicio import registrar_evento

    await run_in_threadpool(
        registrar_evento,
        tipo,
        descripcion,
        nivel=nivel,
        detalle=detalle,
        request=request,
    )


def registrar_manejadores(app: FastAPI) -> None:
    from modulos.monitoreo.modelo import Nivel, TipoEvento

    @app.exception_handler(ErrorImportacion)
    async def error_importacion(request: Request, error):
        await _registrar_en_bitacora(
            request,
            TipoEvento.IMPORTACION_FALLIDA,
            Nivel.ADVERTENCIA,
            f"Importación rechazada en {request.url.path}: {error}",
            {"ruta": request.url.path, "motivo": str(error)},
        )
        return respuesta_error(422, str(error))

    @app.exception_handler(RequestValidationError)
    async def error_peticion(_request: Request, error: RequestValidationError):
        for detalle in error.errors():
            if detalle.get("type") == "value_error" and "error" in detalle.get(
                "ctx", {}
            ):
                return respuesta_error(422, str(detalle["ctx"]["error"]))

        return respuesta_error(
            422, "La petición contiene datos faltantes o parámetros inválidos."
        )

    @app.exception_handler(IntegrityError)
    async def error_integridad(_request: Request, error: IntegrityError):
        codigo = error.orig.pgcode if isinstance(error.orig, PsycopError) else None

        mensajes: dict[str, str] = {
            "23503": "Hay una referencia que no existe, como un área inválida.",
            "23505": "Hay valores duplicados en un campo que debe ser único.",
            "23502": "Falta un valor obligatorio.",
            "23514": "Un registro incumple una restricción de la tabla.",
        }

        mensaje = mensajes.get(codigo) if codigo is not None else None

        return respuesta_error(
            422,
            mensaje or "Los datos incumplen una restricción de la base de datos.",
        )

    @app.exception_handler(DataError)
    async def error_datos(_request: Request, error):
        return respuesta_error(
            422, "Hay un valor incompatible con el tipo o tamaño de una columna"
        )

    @app.exception_handler(OperationalError)
    async def error_conexion_bd(_request: Request, error):
        return respuesta_error(
            503, "No se pudo conectar con la base de datos. Intenta de nuevo."
        )

    @app.exception_handler(HTTPException)
    async def error_http(_request: Request, error: HTTPException):
        if isinstance(error, FastAPIHTTPException) and isinstance(error.detail, str):
            mensaje = error.detail
        else:
            mensaje = "No se pudo procesar la petición"

        return respuesta_error(error.status_code, mensaje, headers=error.headers)

    @app.exception_handler(Exception)
    async def error_inesperado(request: Request, error: Exception):
        await _registrar_en_bitacora(
            request,
            TipoEvento.ERROR,
            Nivel.ERROR,
            f"Error inesperado en {request.method} {request.url.path}: "
            f"{type(error).__name__}",
            {
                "metodo": request.method,
                "ruta": request.url.path,
                "excepcion": type(error).__name__,
                "mensaje": str(error)[:1000],
            },
        )
        return respuesta_error(
            500, "Ocurrió un error interno al procesar la operación."
        )
