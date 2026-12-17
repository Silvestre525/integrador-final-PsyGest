"""Reglas de negocio para la gestion de historias clinicas (RF-05 y RF-09)."""

import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.historia_clinica import HistoriaClinica
from repositories import historia_clinica_repository
from schemas.historia_clinica import HistoriaClinicaCreate, HistoriaClinicaUpdate
from services import paciente_service
from services.exceptions import (
    ConflictoEstadoError,
    RecursoNoEncontradoError,
    SolicitudInvalidaError,
)

logger = logging.getLogger(__name__)


def crear_historia_clinica(
    db: Session,
    usuario_id: int,
    paciente_id: int,
    datos: HistoriaClinicaCreate,
) -> HistoriaClinica:
    """Crea la unica historia clinica de un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)

    existente = historia_clinica_repository.obtener_por_paciente_id(
        db, paciente_id
    )
    if existente is not None:
        raise ConflictoEstadoError(
            "El paciente ya tiene una historia clinica registrada"
        )

    historia = HistoriaClinica(
        **datos.model_dump(),
        paciente_id=paciente_id,
    )
    try:
        creada = historia_clinica_repository.crear(db, historia)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictoEstadoError(
            "El paciente ya tiene una historia clinica registrada"
        ) from exc

    logger.info(
        "Historia clinica creada: id=%s paciente_id=%s",
        creada.id,
        paciente_id,
    )
    return creada


def obtener_historia_clinica(
    db: Session, usuario_id: int, paciente_id: int
) -> HistoriaClinica:
    """Obtiene la historia clinica de un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)

    historia = historia_clinica_repository.obtener_por_paciente_id(
        db, paciente_id
    )
    if historia is None:
        raise RecursoNoEncontradoError("Historia clinica no encontrada")
    return historia


def actualizar_historia_clinica(
    db: Session,
    usuario_id: int,
    paciente_id: int,
    datos: HistoriaClinicaUpdate,
) -> HistoriaClinica:
    """Actualiza la historia clinica unica de un paciente propio sin duplicarla."""
    historia = obtener_historia_clinica(db, usuario_id, paciente_id)
    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        raise SolicitudInvalidaError(
            "Debe enviar al menos un campo para actualizar"
        )

    for campo, valor in cambios.items():
        setattr(historia, campo, valor)

    actualizada = historia_clinica_repository.guardar(db, historia)
    logger.info(
        "Historia clinica actualizada: id=%s paciente_id=%s campos=%s",
        actualizada.id,
        paciente_id,
        sorted(cambios),
    )
    return actualizada
