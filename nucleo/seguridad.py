from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import HTTPException, status

from nucleo.config import config

_hasher = PasswordHasher()


def generar_hash(contrasena: str) -> str:
    return _hasher.hash(contrasena)


def verificar_contrasena(contrasena: str, pwd_hash: str) -> bool:
    try:
        return _hasher.verify(pwd_hash, contrasena)
    except VerificationError, InvalidHashError:
        return False


def necesita_rehash(pwd_hash: str) -> bool:
    try:
        return _hasher.check_needs_rehash(pwd_hash)
    except InvalidHashError:
        return True


def _error_credenciales(mensaje: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=mensaje,
        headers={"WWW-Authenticate": "Bearer"},
    )


def crear_token(usuario_id: int) -> str:
    ahora = datetime.now(UTC)

    payload = {
        "sub": str(usuario_id),
        "iat": ahora,
        "exp": ahora + timedelta(minutes=config.jwt_minutos_expiracion),
    }

    return jwt.encode(payload, config.jwt_secreto, algorithm=config.jwt_algoritmo)


def decodificar_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            config.jwt_secreto,
            algorithms=[config.jwt_algoritmo],
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.ExpiredSignatureError as error:
        raise _error_credenciales("La sesión expiró, inicia sesión de nuevo") from error
    except jwt.InvalidTokenError as error:
        raise _error_credenciales("Token inválido") from error
