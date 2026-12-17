"""Consultas y persistencia SQLAlchemy para Etiqueta y PacienteEtiqueta."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.etiqueta import Etiqueta
from models.paciente_etiqueta import PacienteEtiqueta


def crear(db: Session, etiqueta: Etiqueta) -> Etiqueta:
    """Persiste una nueva etiqueta en el catalogo global."""
    db.add(etiqueta)
    db.commit()
    db.refresh(etiqueta)
    return etiqueta


def listar_todas(db: Session) -> list[Etiqueta]:
    """Lista todas las etiquetas del catalogo ordenadas alfabeticamente."""
    stmt = select(Etiqueta).order_by(func.lower(Etiqueta.nombre), Etiqueta.id)
    return list(db.scalars(stmt).all())


def obtener_por_id(db: Session, etiqueta_id: int) -> Etiqueta | None:
    """Devuelve una etiqueta por id o None si no existe."""
    return db.get(Etiqueta, etiqueta_id)


def obtener_por_nombre(db: Session, nombre: str) -> Etiqueta | None:
    """Busca una etiqueta por nombre sin distinguir mayusculas ni minusculas."""
    stmt = select(Etiqueta).where(
        func.lower(Etiqueta.nombre) == nombre.strip().lower()
    )
    return db.scalar(stmt)


def guardar(db: Session, etiqueta: Etiqueta) -> Etiqueta:
    """Confirma cambios sobre una etiqueta existente."""
    db.commit()
    db.refresh(etiqueta)
    return etiqueta


def tiene_asignaciones(db: Session, etiqueta_id: int) -> bool:
    """Indica si la etiqueta esta asignada actualmente a al menos un paciente."""
    stmt = (
        select(PacienteEtiqueta.paciente_id)
        .where(PacienteEtiqueta.etiqueta_id == etiqueta_id)
        .limit(1)
    )
    return db.scalar(stmt) is not None


def eliminar(db: Session, etiqueta: Etiqueta) -> None:
    """Elimina una etiqueta del catalogo global."""
    db.delete(etiqueta)
    db.commit()


def listar_por_paciente(db: Session, paciente_id: int) -> list[Etiqueta]:
    """Lista las etiquetas asignadas a un paciente ordenadas por nombre."""
    stmt = (
        select(Etiqueta)
        .join(PacienteEtiqueta, PacienteEtiqueta.etiqueta_id == Etiqueta.id)
        .where(PacienteEtiqueta.paciente_id == paciente_id)
        .order_by(func.lower(Etiqueta.nombre), Etiqueta.id)
    )
    return list(db.scalars(stmt).all())


def obtener_asociacion(
    db: Session, paciente_id: int, etiqueta_id: int
) -> PacienteEtiqueta | None:
    """Devuelve la asociacion paciente-etiqueta si existe."""
    stmt = select(PacienteEtiqueta).where(
        PacienteEtiqueta.paciente_id == paciente_id,
        PacienteEtiqueta.etiqueta_id == etiqueta_id,
    )
    return db.scalar(stmt)


def crear_asociacion(
    db: Session, paciente_id: int, etiqueta_id: int
) -> PacienteEtiqueta:
    """Asocia una etiqueta existente a un paciente."""
    asociacion = PacienteEtiqueta(
        paciente_id=paciente_id, etiqueta_id=etiqueta_id
    )
    db.add(asociacion)
    db.commit()
    return asociacion


def eliminar_asociacion(db: Session, asociacion: PacienteEtiqueta) -> None:
    """Quita una asociacion paciente-etiqueta sin borrar la etiqueta global."""
    db.delete(asociacion)
    db.commit()
