"""Consultas y persistencia SQLAlchemy para la entidad Sesion."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.sesion import Sesion


def crear(db: Session, sesion: Sesion) -> Sesion:
    """Persiste una nueva sesion y devuelve la instancia actualizada."""
    db.add(sesion)
    db.commit()
    db.refresh(sesion)
    return sesion


def listar_por_paciente(db: Session, paciente_id: int) -> list[Sesion]:
    """Lista todas las sesiones de un paciente ordenadas de mas reciente a mas antigua."""
    stmt = (
        select(Sesion)
        .where(Sesion.paciente_id == paciente_id)
        .order_by(Sesion.fecha.desc(), Sesion.id.desc())
    )
    return list(db.scalars(stmt).all())


def obtener_por_id_y_paciente(
    db: Session, sesion_id: int, paciente_id: int
) -> Sesion | None:
    """Devuelve una sesion solo si coincide tanto su id como el paciente indicado."""
    stmt = select(Sesion).where(
        Sesion.id == sesion_id,
        Sesion.paciente_id == paciente_id,
    )
    return db.scalar(stmt)
