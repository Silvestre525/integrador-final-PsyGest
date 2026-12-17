"""Consultas y persistencia SQLAlchemy para la entidad Paciente."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.paciente import Paciente
from models.paciente_etiqueta import PacienteEtiqueta


def crear(db: Session, paciente: Paciente) -> Paciente:
    """Persiste un paciente nuevo y devuelve la instancia actualizada."""
    db.add(paciente)
    db.commit()
    db.refresh(paciente)
    return paciente


def listar_por_usuario(
    db: Session,
    usuario_id: int,
    *,
    activo: bool | None = True,
    etiqueta_id: int | None = None,
) -> list[Paciente]:
    """Lista pacientes del profesional con filtro opcional de estado y etiqueta."""
    stmt = select(Paciente).where(Paciente.usuario_id == usuario_id)

    if activo is not None:
        stmt = stmt.where(Paciente.activo.is_(activo))

    if etiqueta_id is not None:
        stmt = stmt.join(
            PacienteEtiqueta, PacienteEtiqueta.paciente_id == Paciente.id
        ).where(PacienteEtiqueta.etiqueta_id == etiqueta_id)

    stmt = stmt.order_by(Paciente.id)
    return list(db.scalars(stmt).all())


def obtener_por_id_y_usuario(
    db: Session, paciente_id: int, usuario_id: int
) -> Paciente | None:
    """Devuelve un paciente solo si coincide tanto su id como su profesional."""
    stmt = select(Paciente).where(
        Paciente.id == paciente_id,
        Paciente.usuario_id == usuario_id,
    )
    return db.scalar(stmt)


def guardar(db: Session, paciente: Paciente) -> Paciente:
    """Confirma cambios sobre un paciente existente."""
    db.commit()
    db.refresh(paciente)
    return paciente
