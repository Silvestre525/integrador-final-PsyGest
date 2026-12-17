"""Rutas HTTP para el registro y consulta de sesiones (RF-06)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.sesion import Sesion
from models.usuario import Usuario
from routers.dependencias import require_professional
from schemas.sesion import SesionCreate, SesionResponse
from services import sesion_service
from services.exceptions import RecursoNoEncontradoError

router = APIRouter(
    prefix="/pacientes/{paciente_id}/sesiones",
    tags=["Sesiones"],
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SesionResponse,
)
def registrar(
    paciente_id: int,
    datos: SesionCreate,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Sesion:
    """Registra una nueva sesion para un paciente propio."""
    try:
        return sesion_service.registrar_sesion(
            db, profesional.id, paciente_id, datos
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.get("", response_model=list[SesionResponse])
def listar(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> list[Sesion]:
    """Lista las sesiones de un paciente propio."""
    try:
        return sesion_service.listar_sesiones(db, profesional.id, paciente_id)
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.get("/{sesion_id}", response_model=SesionResponse)
def obtener(
    paciente_id: int,
    sesion_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Sesion:
    """Consulta una sesion puntual de un paciente propio."""
    try:
        return sesion_service.obtener_sesion(
            db, profesional.id, paciente_id, sesion_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
