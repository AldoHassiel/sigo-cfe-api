"""Hash de contraseñas con scrypt (incluido en Python, sin dependencias extra).

Formato guardado: scrypt$n$r$p$sal_hex$hash_hex
"""

import hashlib
import hmac
import secrets

_N = 2**14
_R = 8
_P = 1
_LONGITUD = 64


def generar_hash(contrasena: str) -> str:
    sal = secrets.token_bytes(16)
    clave = hashlib.scrypt(
        contrasena.encode(), salt=sal, n=_N, r=_R, p=_P, dklen=_LONGITUD
    )
    return f"scrypt${_N}${_R}${_P}${sal.hex()}${clave.hex()}"


def verificar_contrasena(contrasena: str, pwd_hash: str) -> bool:
    try:
        algoritmo, n, r, p, sal, clave = pwd_hash.split("$")
        if algoritmo != "scrypt":
            return False
        calculada = hashlib.scrypt(
            contrasena.encode(),
            salt=bytes.fromhex(sal),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(bytes.fromhex(clave)),
        )
    except ValueError:
        return False

    return hmac.compare_digest(calculada.hex(), clave)
