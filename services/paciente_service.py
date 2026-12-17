"""Reglas de negocio para la gestion de pacientes (RF-03 y RF-04)."""

import logging

from sqlalchemy.orm import Session

from models.paciente import Paciente
from repositories import paciente_repository
from schemas.paciente import PacienteCreate, PacienteUpdate
from services.exceptions import (
    ConflictoEstadoError,
    RecursoNoEncontradoError,
    SolicitudInvalidaError,
)

logger = logging.getLogger(__name__)


def crear_paciente(
    db: Session, usuario_id: int, datos: PacienteCreate
) -> Paciente:
    """Da de alta un paciente activo perteneciente al profesional autenticado."""
    paciente = Paciente(
        **datos.model_dump(),
        usuario_id=usuario_id,
        activo=True,
    )
    creado = paciente_repository.crear(db, paciente)
    logger.info("Paciente creado: id=%s", creado.id)
    return creado


def listar_pacientes(
    db: Session,
    usuario_id: int,
    *,
    activo: bool | None = True,
    etiqueta_id: int | None = None,
) -> list[Paciente]:
    """Lista los pacientes propios.

    Por defecto devuelve solo los activos (`activo=True`). Pasar `activo=False`
    permite consultar los inactivos para reactivarlos, y `activo=None` devuelve
    todos los pacientes del profesional.
    """
    return paciente_repository.listar_por_usuario(
        db,
        usuario_id,
        activo=activo,
        etiqueta_id=etiqueta_id,
    )


def obtener_paciente(
    db: Session, usuario_id: int, paciente_id: int
) -> Paciente:
    """Obtiene un paciente propio o lanza error si no existe o es de otro profesional."""
    paciente = paciente_repository.obtener_por_id_y_usuario(
        db, paciente_id, usuario_id
    )
    if paciente is None:
        raise RecursoNoEncontradoError("Paciente no encontrado")
    return paciente


def actualizar_paciente(
    db: Session,
    usuario_id: int,
    paciente_id: int,
    datos: PacienteUpdate,
) -> Paciente:
    """Modifica solo los campos enviados de un paciente propio."""
    paciente = obtener_paciente(db, usuario_id, paciente_id)
    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        raise SolicitudInvalidaError(
            "Debe enviar al menos un campo para actualizar"
        )

    for campo, valor in cambios.items():
        setattr(paciente, campo, valor)

    actualizado = paciente_repository.guardar(db, paciente)
    logger.info(
        "Paciente actualizado: id=%s campos=%s",
        actualizado.id,
        sorted(cambios),
    )
    return actualizado


def desactivar_paciente(
    db: Session, usuario_id: int, paciente_id: int
) -> Paciente:
    """Realiza la baja logica de un paciente sin borrar su informacion."""
    paciente = obtener_paciente(db, usuario_id, paciente_id)
    if not paciente.activo:
        raise ConflictoEstadoError("El paciente ya se encuentra inactivo")

    paciente.activo = False
    actualizado = paciente_repository.guardar(db, paciente)
    logger.info("Paciente desactivado: id=%s", actualizado.id)
    return actualizado


def reactivar_paciente(
    db: Session, usuario_id: int, paciente_id: int
) -> Paciente:
    """Reactiva un paciente dado de baja logicamente."""
    paciente = obtener_paciente(db, usuario_id, paciente_id)
    if paciente.activo:
        raise ConflictoEstadoError("El paciente ya se encuentra activo")

    paciente.activo = True
    actualizado = paciente_repository.guardar(db, paciente)
    logger.info("Paciente reactivado: id=%s", actualizado.id)
    return actualizado
