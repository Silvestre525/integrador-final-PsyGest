from datetime import datetime

from sqlalchemy import Select, literal_column, select
from sqlalchemy.orm import Session

from models.paciente import Paciente
from models.turno import Turno
from models.usuario import Usuario


def _agenda(profesional_id: int) -> Select[tuple[Turno]]:
    return (
        select(Turno).join(Turno.paciente).where(Paciente.usuario_id == profesional_id)
    )


def bloquear_paciente_propio(
    db: Session, paciente_id: int, profesional_id: int
) -> Paciente | None:
    consulta = (
        select(Paciente)
        .where(Paciente.id == paciente_id, Paciente.usuario_id == profesional_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return db.scalar(consulta)


def bloquear_agenda(db: Session, profesional_id: int) -> bool:
    consulta = (
        select(Usuario.id)
        .where(Usuario.id == profesional_id, Usuario.activo.is_(True))
        .with_for_update()
    )
    return db.scalar(consulta) is not None


def buscar_turno_propio(
    db: Session, turno_id: int, profesional_id: int
) -> Turno | None:
    return db.scalar(_agenda(profesional_id).where(Turno.id == turno_id))


def listar_turnos_propios(db: Session, profesional_id: int) -> list[Turno]:
    return list(
        db.scalars(_agenda(profesional_id).order_by(Turno.fecha_hora, Turno.id))
    )


def existe_superposicion(
    db: Session,
    profesional_id: int,
    inicio: datetime,
    fin: datetime,
    excluir_turno_id: int | None = None,
) -> bool:
    fin_existente = Turno.fecha_hora + Turno.duracion * literal_column(
        "INTERVAL '1 minute'"
    )
    consulta = _agenda(profesional_id).where(
        Turno.estado != "cancelado",
        Turno.fecha_hora < fin,
        fin_existente > inicio,
    )
    if excluir_turno_id is not None:
        consulta = consulta.where(Turno.id != excluir_turno_id)
    return bool(db.scalar(select(consulta.exists())))


def guardar_turno(db: Session, turno: Turno) -> None:
    db.add(turno)
