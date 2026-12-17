"""Esquemas Pydantic para la gestion de pacientes (RF-03 y RF-04)."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PacienteCreate(BaseModel):
    """Datos aceptados para dar de alta un paciente.

    El profesional propietario (`usuario_id`) y el estado inicial (`activo=True`)
    se asignan en el servidor, nunca desde la entrada del cliente.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)
    apellido: str = Field(min_length=1, max_length=100)
    documento: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=30)

    @field_validator("documento", "telefono")
    @classmethod
    def vacio_a_none(cls, valor: str | None) -> str | None:
        if valor == "":
            return None
        return valor


class PacienteUpdate(BaseModel):
    """Datos aceptados para modificar parcialmente un paciente existente."""

    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    apellido: str | None = Field(default=None, min_length=1, max_length=100)
    documento: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=30)

    @field_validator("documento", "telefono")
    @classmethod
    def vacio_a_none(cls, valor: str | None) -> str | None:
        if valor == "":
            return None
        return valor

    @model_validator(mode="after")
    def validar_obligatorios_no_nulos(self) -> "PacienteUpdate":
        if "nombre" in self.model_fields_set and self.nombre is None:
            raise ValueError("El nombre no puede ser nulo")
        if "apellido" in self.model_fields_set and self.apellido is None:
            raise ValueError("El apellido no puede ser nulo")
        return self


class PacienteResponse(BaseModel):
    """Representacion publica de un paciente devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    apellido: str
    documento: str | None
    telefono: str | None
    activo: bool
