"""Consultas y persistencia SQLAlchemy para HistoriaClinica."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.historia_clinica import HistoriaClinica


def crear(db: Session, historia: HistoriaClinica) -> HistoriaClinica:
    """Persiste una nueva historia clinica y devuelve la instancia actualizada."""
    db.add(historia)
    db.commit()
    db.refresh(historia)
    return historia


def obtener_por_paciente_id(
    db: Session, paciente_id: int
) -> HistoriaClinica | None:
    """Devuelve la historia clinica unica de un paciente, o None si no existe."""
    stmt = select(HistoriaClinica).where(
        HistoriaClinica.paciente_id == paciente_id
    )
    return db.scalar(stmt)


def guardar(db: Session, historia: HistoriaClinica) -> HistoriaClinica:
    """Confirma cambios sobre una historia clinica existente."""
    db.commit()
    db.refresh(historia)
    return historia
