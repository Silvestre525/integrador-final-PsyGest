"""Esquemas Pydantic para la gestion de historias clinicas (RF-05)."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class HistoriaClinicaCreate(BaseModel):
    """Datos aceptados para crear la historia clinica unica de un paciente.

    El paciente asociado (`paciente_id`) llega por contexto de ruta/servicio y
    su pertenencia al profesional autenticado se valida antes de crear.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    antecedentes: str | None = None
    motivo_consulta: str | None = None
    fecha_apertura: date = Field(default_factory=date.today)

    @field_validator("antecedentes", "motivo_consulta")
    @classmethod
    def vacio_a_none(cls, valor: str | None) -> str | None:
        if valor == "":
            return None
        return valor


class HistoriaClinicaUpdate(BaseModel):
    """Datos aceptados para actualizar parcialmente una historia clinica."""

    model_config = ConfigDict(str_strip_whitespace=True)

    antecedentes: str | None = None
    motivo_consulta: str | None = None
    fecha_apertura: date | None = None

    @field_validator("antecedentes", "motivo_consulta")
    @classmethod
    def vacio_a_none(cls, valor: str | None) -> str | None:
        if valor == "":
            return None
        return valor

    @model_validator(mode="after")
    def validar_fecha_apertura_no_nula(self) -> "HistoriaClinicaUpdate":
        if "fecha_apertura" in self.model_fields_set and self.fecha_apertura is None:
            raise ValueError("La fecha de apertura no puede ser nula")
        return self


class HistoriaClinicaResponse(BaseModel):
    """Representacion de la historia clinica devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    paciente_id: int
    antecedentes: str | None
    motivo_consulta: str | None
    fecha_apertura: date
