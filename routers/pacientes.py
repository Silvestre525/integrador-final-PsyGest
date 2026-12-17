"""Rutas HTTP para pacientes, baja logica/reactivacion y sus etiquetas (RF-03, RF-04, RF-08)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.etiqueta import Etiqueta
from models.paciente import Paciente
from models.usuario import Usuario
from routers.dependencias import require_professional
from schemas.etiqueta import EtiquetaResponse
from schemas.paciente import PacienteCreate, PacienteResponse, PacienteUpdate
from services import etiqueta_service, paciente_service
from services.exceptions import (
    ConflictoEstadoError,
    RecursoNoEncontradoError,
    SolicitudInvalidaError,
)

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=PacienteResponse,
)
def crear(
    datos: PacienteCreate,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Paciente:
    """Da de alta un paciente perteneciente al profesional autenticado."""
    return paciente_service.crear_paciente(db, profesional.id, datos)


@router.get("", response_model=list[PacienteResponse])
def listar(
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
    activo: bool | None = True,
    etiqueta_id: int | None = None,
) -> list[Paciente]:
    """Lista los pacientes propios filtrando opcionalmente por estado y etiqueta."""
    return paciente_service.listar_pacientes(
        db,
        profesional.id,
        activo=activo,
        etiqueta_id=etiqueta_id,
    )


@router.get("/{paciente_id}", response_model=PacienteResponse)
def obtener(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Paciente:
    """Devuelve un paciente puntual del profesional autenticado."""
    try:
        return paciente_service.obtener_paciente(db, profesional.id, paciente_id)
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.patch("/{paciente_id}", response_model=PacienteResponse)
def actualizar(
    paciente_id: int,
    datos: PacienteUpdate,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Paciente:
    """Modifica parcialmente un paciente propio."""
    try:
        return paciente_service.actualizar_paciente(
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


@router.patch("/{paciente_id}/desactivar", response_model=PacienteResponse)
def desactivar(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Paciente:
    """Da de baja logica a un paciente propio sin borrar su informacion."""
    try:
        return paciente_service.desactivar_paciente(
            db, profesional.id, paciente_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.patch("/{paciente_id}/reactivar", response_model=PacienteResponse)
def reactivar(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Paciente:
    """Reactiva un paciente propio previamente dado de baja logica."""
    try:
        return paciente_service.reactivar_paciente(
            db, profesional.id, paciente_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.get("/{paciente_id}/etiquetas", response_model=list[EtiquetaResponse])
def listar_etiquetas(
    paciente_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> list[Etiqueta]:
    """Lista las etiquetas asignadas a un paciente propio."""
    try:
        return etiqueta_service.listar_etiquetas_paciente(
            db, profesional.id, paciente_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.post(
    "/{paciente_id}/etiquetas/{etiqueta_id}",
    status_code=status.HTTP_201_CREATED,
    response_model=EtiquetaResponse,
)
def asignar_etiqueta(
    paciente_id: int,
    etiqueta_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> Etiqueta:
    """Asigna una etiqueta existente del catalogo a un paciente propio."""
    try:
        return etiqueta_service.asignar_etiqueta_a_paciente(
            db, profesional.id, paciente_id, etiqueta_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.delete(
    "/{paciente_id}/etiquetas/{etiqueta_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def quitar_etiqueta(
    paciente_id: int,
    etiqueta_id: int,
    profesional: Annotated[Usuario, Depends(require_professional)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Quita una etiqueta de un paciente propio sin eliminar la etiqueta global."""
    try:
        etiqueta_service.quitar_etiqueta_de_paciente(
            db, profesional.id, paciente_id, etiqueta_id
        )
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
