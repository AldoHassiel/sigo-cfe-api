from pydantic import EmailStr
from sqlmodel import Field, SQLModel

from modulos.usuarios.esquemas import UsuarioRespuesta


class LoginEntrada(SQLModel):
    correo: EmailStr
    contrasena: str = Field(min_length=1, max_length=128)


class TokenRespuesta(SQLModel):
    access_token: str
    token_type: str = "bearer"
    expira_en: int
    usuario: UsuarioRespuesta
