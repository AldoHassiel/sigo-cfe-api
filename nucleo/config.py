from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    db_url: str
    jwt_secreto: str
    jwt_algoritmo: str = "HS256"
    jwt_minutos_expiracion: int = 480
    entorno: str = "desarrollo"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


config = Config()  # type: ignore[call-arg]
