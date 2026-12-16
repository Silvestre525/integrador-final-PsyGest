from typing import Literal

from pydantic import AliasPath, BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator

from security import validate_password


class RegistroUsuario(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    email: EmailStr
    password: SecretStr

    @field_validator("email", mode="before")
    @classmethod
    def quitar_espacios_email(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("password")
    @classmethod
    def validar_password(cls, value: SecretStr) -> SecretStr:
        validate_password(value.get_secret_value())
        return value


class UsuarioEstadoUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    activo: bool = Field(strict=True)


class UsuarioPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    activo: bool
    rol: str = Field(validation_alias=AliasPath("rol", "nombre"))


class TokenAcceso(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
