"""Rutas HTTP para el catalogo global de etiquetas (RF-02)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.etiqueta import Etiqueta
from models.usuario import Usuario
from routers.dependencias import get_current_user, require_admin
from schemas.etiqueta import EtiquetaCreate, EtiquetaResponse, EtiquetaUpdate
from services import etiqueta_service
from services.exceptions import ConflictoEstadoError, RecursoNoEncontradoError

router = APIRouter(prefix="/etiquetas", tags=["Etiquetas"])


@router.get("", response_model=list[EtiquetaResponse])
def listar(
    _: Annotated[Usuario, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[Etiqueta]:
    """Lista todas las etiquetas del catalogo global (profesionales y administradores)."""
    return etiqueta_service.listar_etiquetas(db)


@router.get("/{etiqueta_id}", response_model=EtiquetaResponse)
def obtener(
    etiqueta_id: int,
    _: Annotated[Usuario, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Etiqueta:
    """Devuelve una etiqueta puntual del catalogo global."""
    try:
        return etiqueta_service.obtener_etiqueta(db, etiqueta_id)
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EtiquetaResponse,
)
def crear(
    datos: EtiquetaCreate,
    _: Annotated[Usuario, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> Etiqueta:
    """Crea una nueva etiqueta en el catalogo global (solo administrador)."""
    try:
        return etiqueta_service.crear_etiqueta(db, datos)
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.patch("/{etiqueta_id}", response_model=EtiquetaResponse)
def actualizar(
    etiqueta_id: int,
    datos: EtiquetaUpdate,
    _: Annotated[Usuario, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> Etiqueta:
    """Renombra una etiqueta del catalogo global (solo administrador)."""
    try:
        return etiqueta_service.actualizar_etiqueta(db, etiqueta_id, datos)
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None


@router.delete("/{etiqueta_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(
    etiqueta_id: int,
    _: Annotated[Usuario, Depends(require_admin)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    """Elimina una etiqueta no utilizada del catalogo global (solo administrador)."""
    try:
        etiqueta_service.eliminar_etiqueta(db, etiqueta_id)
    except RecursoNoEncontradoError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except ConflictoEstadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None
