from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    database_url: str = Field(
        validation_alias="DATABASE_URL",
        pattern=r"^postgresql\+psycopg://",
        repr=False,
    )

    jwt_secret_key: SecretStr = Field(validation_alias="JWT_SECRET_KEY", min_length=32)
    jwt_algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0, le=1440)
    login_requests_per_minute: int = Field(default=5, gt=0)
    registro_requests_per_minute: int = Field(default=3, gt=0)

    @field_validator("jwt_secret_key")
    @classmethod
    def validar_clave_jwt(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().strip()) < 32:
            raise ValueError("JWT_SECRET_KEY debe tener al menos 32 caracteres útiles.")
        return value


settings = Settings()
