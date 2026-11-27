import sys
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from modulos.usuarios.esquemas import SupervisorCrear
from modulos.usuarios.modelo import Rol
from modulos.usuarios.servicio import crear_usuario
from nucleo.db import crear_tablas, engine


def pedir_datos() -> SupervisorCrear:
    nombre = input("Nombre: ")
    correo = input("Correo: ")
    contrasena = getpass("Contraseña (mínimo 8 caracteres): ")
    confirmacion = getpass("Confirma la contraseña: ")

    if contrasena != confirmacion:
        sys.exit("Las contraseñas no coinciden.")

    try:
        return SupervisorCrear(nombre=nombre, correo=correo, contrasena=contrasena)
    except ValidationError as error:
        campos = ", ".join(str(e["loc"][0]) for e in error.errors())
        sys.exit(f"Datos inválidos en: {campos}")


def main() -> None:
    crear_tablas()
    datos = pedir_datos()

    with Session(engine) as session:
        try:
            admin = crear_usuario(
                session, datos, rol=Rol.ADMIN, debe_cambiar_contrasena=False
            )
        except IntegrityError:
            sys.exit(f"Ya existe un usuario con el correo {datos.correo}.")

    print(f"Admin creado: id={admin.id}, {admin.nombre} <{admin.correo}>")


if __name__ == "__main__":
    main()
