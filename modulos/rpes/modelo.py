from sqlmodel import Field, SQLModel


class Rpe(SQLModel, table=True):
    """Nombre del trabajador asociado a cada RPE.

    Se guarda o actualiza cada vez que se genera una conciliación,
    porque el nombre puede cambiar entre conciliaciones.
    """

    rpe: str = Field(primary_key=True)
    nombre: str
