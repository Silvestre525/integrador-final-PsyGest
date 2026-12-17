from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    NaiveDatetime,
    model_validator,
)


def _exigir_hora(value: object) -> object:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str) and len(value) > 10 and value[10] in "Tt ":
        return value
    raise ValueError("Ingresá la fecha y la hora en formato ISO 8601.")


FechaHora = Annotated[NaiveDatetime, BeforeValidator(_exigir_hora)]
EnteroPositivo = Annotated[int, Field(strict=True, gt=0, le=2_147_483_647)]


class TurnoCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fecha_hora: FechaHora
    duracion: EnteroPositivo
    paciente_id: EnteroPositivo


class TurnoActualizar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fecha_hora: FechaHora | None = None
    duracion: EnteroPositivo | None = None

    @model_validator(mode="after")
    def validar_cambios(self) -> Self:
        campos = self.model_fields_set
        if not campos or any(getattr(self, campo) is None for campo in campos):
            raise ValueError(
                "Enviá al menos un campo para actualizar, sin valores nulos."
            )
        return self


class TurnoPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_hora: NaiveDatetime
    duracion: int
    estado: Literal["programado", "cancelado", "realizado"]
    paciente_id: int
