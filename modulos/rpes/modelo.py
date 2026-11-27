from sqlmodel import Field, SQLModel


class Rpe(SQLModel, table=True):
    rpe: str = Field(primary_key=True)
    nombre: str
