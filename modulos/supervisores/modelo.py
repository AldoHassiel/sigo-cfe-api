from sqlmodel import Field, SQLModel


class Supervisor(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    correo: str = Field(unique=True, index=True)
    pwd_hash: str
