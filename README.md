# SIGO CFE API

API de SIGO CFE. Da soporte a la aplicación web y administra sellos, medidores y horas extras.

## Índice

- [Tecnologías](#tecnologías)
- [Cómo empezar](#cómo-empezar)
  - [Requisitos](#requisitos)
  - [Instalación](#instalación)
  - [Variables de entorno](#variables-de-entorno)
- [Cómo ejecutarlo](#cómo-ejecutarlo)
- [Cómo contribuir](#cómo-contribuir)

## Tecnologías

| Tecnología | Uso |
| --- | --- |
| [Python](https://www.python.org/) | Lenguaje de programación |
| [FastAPI](https://fastapi.tiangolo.com/) | Framework de la API |
| [SQLModel](https://sqlmodel.tiangolo.com/) | Modelos y acceso a la base de datos |
| [PostgreSQL](https://www.postgresql.org/) | Base de datos |
| [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) | Configuración por variables de entorno |
| [PyJWT](https://pyjwt.readthedocs.io/) | Tokens de autenticación |
| [Argon2](https://argon2-cffi.readthedocs.io/) | Cifrado de contraseñas |
| [pandas](https://pandas.pydata.org/) | Importación de archivos de Excel |
| [uv](https://docs.astral.sh/uv/) | Gestión de dependencias |
| [Ruff](https://docs.astral.sh/ruff/) | Linter y formateador |

## Cómo empezar

### Requisitos

- [Python 3.14+](https://www.python.org/)
- [uv](https://docs.astral.sh/uv/)
- [PostgreSQL](https://www.postgresql.org/)

### Instalación

```bash
git clone https://github.com/AldoHassiel/sigo-cfe-api.git
cd sigo-cfe-api
uv sync
```

### Variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
DB_URL=postgresql://usuario:contraseña@localhost:5432/sigo
JWT_SECRETO=una-clave-secreta-larga
JWT_ALGORITMO=HS256
JWT_MINUTOS_EXPIRACION=480
ENTORNO=desarrollo
```

`DB_URL` y `JWT_SECRETO` son obligatorias; las demás tienen valores por defecto.

## Cómo ejecutarlo

Crea el primer usuario administrador:

```bash
uv run python -m scripts.crear_admin
```

Inicia el servidor en modo desarrollo:

```bash
uv run fastapi dev main.py
```

Las tablas se crean automáticamente al arrancar. La API queda disponible en `http://localhost:8000` y la documentación interactiva en `http://localhost:8000/docs`.

Para producción:

```bash
uv run fastapi run main.py
```

## Cómo contribuir

1. Haz un fork del repositorio.
2. Crea una rama a partir de `master`: `git checkout -b feat/mi-cambio`.
3. Realiza tus cambios y verifica el estilo con `uvx ruff check .` y `uvx ruff format .`.
4. Haz commit siguiendo [Conventional Commits](https://www.conventionalcommits.org/es/) (`feat:`, `fix:`, `refactor:`...).
5. Sube tu rama y abre un Pull Request describiendo el cambio.
