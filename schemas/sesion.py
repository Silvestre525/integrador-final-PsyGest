"""Esquemas Pydantic para el registro y consulta de sesiones (RF-06)."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SesionCreate(BaseModel):
    """Datos aceptados para registrar una sesion de un paciente propio.

    El paciente asociado (`paciente_id`) se valida desde la ruta/servicio
    comprobando que pertenezca al profesional autenticado.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    fecha: date = Field(default_factory=date.today)
    temas: str | None = None
    observaciones: str | None = None
    evolucion: str | None = None

    @field_validator("temas", "observaciones", "evolucion")
    @classmethod
    def vacio_a_none(cls, valor: str | None) -> str | None:
        if valor == "":
            return None
        return valor


class SesionResponse(BaseModel):
    """Representacion de una sesion devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    paciente_id: int
    fecha: date
    temas: str | None
    observaciones: str | None
    evolucion: str | None
