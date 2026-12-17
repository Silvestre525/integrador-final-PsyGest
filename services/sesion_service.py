"""Reglas de negocio para el registro y consulta de sesiones (RF-06 y RF-09)."""

import logging

from sqlalchemy.orm import Session

from models.sesion import Sesion
from repositories import sesion_repository
from schemas.sesion import SesionCreate
from services import paciente_service
from services.exceptions import RecursoNoEncontradoError

logger = logging.getLogger(__name__)


def registrar_sesion(
    db: Session,
    usuario_id: int,
    paciente_id: int,
    datos: SesionCreate,
) -> Sesion:
    """Registra una nueva sesion para un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)

    sesion = Sesion(
        **datos.model_dump(),
        paciente_id=paciente_id,
    )
    creada = sesion_repository.crear(db, sesion)
    logger.info(
        "Sesion registrada: id=%s paciente_id=%s",
        creada.id,
        paciente_id,
    )
    return creada


def listar_sesiones(
    db: Session, usuario_id: int, paciente_id: int
) -> list[Sesion]:
    """Lista las sesiones de un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)
    return sesion_repository.listar_por_paciente(db, paciente_id)


def obtener_sesion(
    db: Session, usuario_id: int, paciente_id: int, sesion_id: int
) -> Sesion:
    """Obtiene una sesion puntual de un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)

    sesion = sesion_repository.obtener_por_id_y_paciente(
        db, sesion_id, paciente_id
    )
    if sesion is None:
        raise RecursoNoEncontradoError("Sesion no encontrada")
    return sesion
