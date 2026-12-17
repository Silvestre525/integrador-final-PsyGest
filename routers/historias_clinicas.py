"""Rutas HTTP para historias clinicas de pacientes propios (RF-05)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.historia_clinica import HistoriaClinica
from models.usuario import Usuario
from routers.dependencias import require_professional
from schemas.historia_clinica import (
    HistoriaClinicaCreate,
    HistoriaClinicaResponse,
    HistoriaClinicaUpdate,
)
from services import historia_clinica_service
from services.exceptions import (
    ConflictoEstadoError,
    RecursoNoEncontradoError,
    SolicitudInvalidaError,
)

router = APIRouter(
    prefix="/pacientes/{paciente_id}/historia-clinica",
    tags=["Historias clínicas"],
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=HistoriaClinicaResponse,
)
def crear(
    paciente_id: int,
    datos: HistoriaClinicaCreate,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> HistoriaClinica:
    """Crea la historia clinica unica de un paciente propio."""
    try:
        return historia_clinica_service.crear_historia_clinica(
            db, profesional.id, paciente_id, datos
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.get("", response_model=HistoriaClinicaResponse)
def obtener(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> HistoriaClinica:
    """Consulta la historia clinica de un paciente propio."""
    try:
        return historia_clinica_service.obtener_historia_clinica(
            db, profesional.id, paciente_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.patch("", response_model=HistoriaClinicaResponse)
def actualizar(
    paciente_id: int,
    datos: HistoriaClinicaUpdate,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> HistoriaClinica:
    """Actualiza la historia clinica unica de un paciente propio."""
    try:
        return historia_clinica_service.actualizar_historia_clinica(
            db, profesional.id, paciente_id, datos
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except SolicitudInvalidaError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        ) from None
