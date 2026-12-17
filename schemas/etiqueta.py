"""Esquemas Pydantic para catalogo de etiquetas y asignacion a pacientes (RF-02 y RF-08)."""

from pydantic import BaseModel, ConfigDict, Field


class EtiquetaCreate(BaseModel):
    """Datos aceptados para crear una etiqueta en el catalogo global."""

    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)


class EtiquetaUpdate(BaseModel):
    """Datos aceptados para renombrar una etiqueta del catalogo global."""

    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=100)


class EtiquetaResponse(BaseModel):
    """Representacion publica de una etiqueta devuelta por la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
