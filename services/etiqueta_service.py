"""Reglas de negocio para catalogo de etiquetas y asociacion a pacientes (RF-02 y RF-08)."""

import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.etiqueta import Etiqueta
from repositories import etiqueta_repository
from schemas.etiqueta import EtiquetaCreate, EtiquetaUpdate
from services import paciente_service
from services.exceptions import ConflictoEstadoError, RecursoNoEncontradoError

logger = logging.getLogger(__name__)


def crear_etiqueta(db: Session, datos: EtiquetaCreate) -> Etiqueta:
    """Crea una nueva etiqueta en el catalogo global (solo administrador)."""
    if etiqueta_repository.obtener_por_nombre(db, datos.nombre) is not None:
        raise ConflictoEstadoError("Ya existe una etiqueta con ese nombre")

    etiqueta = Etiqueta(nombre=datos.nombre)
    try:
        creada = etiqueta_repository.crear(db, etiqueta)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictoEstadoError(
            "Ya existe una etiqueta con ese nombre"
        ) from exc

    logger.info("Etiqueta creada: id=%s", creada.id)
    return creada


def listar_etiquetas(db: Session) -> list[Etiqueta]:
    """Lista el catalogo global de etiquetas."""
    return etiqueta_repository.listar_todas(db)


def obtener_etiqueta(db: Session, etiqueta_id: int) -> Etiqueta:
    """Obtiene una etiqueta del catalogo por id."""
    etiqueta = etiqueta_repository.obtener_por_id(db, etiqueta_id)
    if etiqueta is None:
        raise RecursoNoEncontradoError("Etiqueta no encontrada")
    return etiqueta


def actualizar_etiqueta(
    db: Session, etiqueta_id: int, datos: EtiquetaUpdate
) -> Etiqueta:
    """Renombra una etiqueta del catalogo global validando unicidad."""
    etiqueta = obtener_etiqueta(db, etiqueta_id)

    existente = etiqueta_repository.obtener_por_nombre(db, datos.nombre)
    if existente is not None and existente.id != etiqueta.id:
        raise ConflictoEstadoError("Ya existe una etiqueta con ese nombre")

    etiqueta.nombre = datos.nombre
    try:
        actualizada = etiqueta_repository.guardar(db, etiqueta)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictoEstadoError(
            "Ya existe una etiqueta con ese nombre"
        ) from exc

    logger.info("Etiqueta actualizada: id=%s", actualizada.id)
    return actualizada


def eliminar_etiqueta(db: Session, etiqueta_id: int) -> None:
    """Elimina una etiqueta del catalogo solo si no esta asignada a ningun paciente."""
    etiqueta = obtener_etiqueta(db, etiqueta_id)

    if etiqueta_repository.tiene_asignaciones(db, etiqueta_id):
        raise ConflictoEstadoError(
            "No se puede eliminar una etiqueta que esta asignada a pacientes"
        )

    try:
        etiqueta_repository.eliminar(db, etiqueta)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictoEstadoError(
            "No se puede eliminar una etiqueta que esta asignada a pacientes"
        ) from exc

    logger.info("Etiqueta eliminada: id=%s", etiqueta_id)


def listar_etiquetas_paciente(
    db: Session, usuario_id: int, paciente_id: int
) -> list[Etiqueta]:
    """Lista las etiquetas asignadas a un paciente propio."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)
    return etiqueta_repository.listar_por_paciente(db, paciente_id)


def asignar_etiqueta_a_paciente(
    db: Session, usuario_id: int, paciente_id: int, etiqueta_id: int
) -> Etiqueta:
    """Asigna una etiqueta existente a un paciente propio evitando duplicados."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)
    etiqueta = obtener_etiqueta(db, etiqueta_id)

    if (
        etiqueta_repository.obtener_asociacion(db, paciente_id, etiqueta_id)
        is not None
    ):
        raise ConflictoEstadoError("La etiqueta ya esta asignada al paciente")

    try:
        etiqueta_repository.crear_asociacion(db, paciente_id, etiqueta_id)
    except IntegrityError as exc:
        db.rollback()
        raise ConflictoEstadoError(
            "La etiqueta ya esta asignada al paciente"
        ) from exc

    logger.info(
        "Etiqueta asignada: paciente_id=%s etiqueta_id=%s",
        paciente_id,
        etiqueta_id,
    )
    return etiqueta


def quitar_etiqueta_de_paciente(
    db: Session, usuario_id: int, paciente_id: int, etiqueta_id: int
) -> None:
    """Quita la asignacion de una etiqueta a un paciente propio sin borrar la etiqueta."""
    paciente_service.obtener_paciente(db, usuario_id, paciente_id)

    asociacion = etiqueta_repository.obtener_asociacion(
        db, paciente_id, etiqueta_id
    )
    if asociacion is None:
        raise RecursoNoEncontradoError(
            "La etiqueta no esta asignada al paciente"
        )

    etiqueta_repository.eliminar_asociacion(db, asociacion)
    logger.info(
        "Etiqueta quitada: paciente_id=%s etiqueta_id=%s",
        paciente_id,
        etiqueta_id,
    )
