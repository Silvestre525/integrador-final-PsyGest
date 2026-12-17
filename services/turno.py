from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from models.turno import Turno
from repositories import turno as repo


class RecursoNoEncontrado(LookupError):
    """El recurso no existe o no pertenece al profesional."""


class ConflictoTurno(ValueError):
    """El horario o el estado del recurso no permiten la operación."""


class IntervaloInvalido(ValueError):
    """El intervalo no puede representarse."""


class ProfesionalInactivo(ValueError):
    """La cuenta ya no estaba activa al adquirir el bloqueo."""


@contextmanager
def _cambio_de_agenda(db: Session, profesional_id: int) -> Iterator[None]:
    try:
        # La autenticación puede haber abierto esta transacción con una consulta.
        if not repo.bloquear_agenda(db, profesional_id):
            raise ProfesionalInactivo
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise


def _comprobar_disponibilidad(
    db: Session,
    profesional_id: int,
    fecha_hora: datetime,
    duracion: int,
    excluir_turno_id: int | None = None,
) -> None:
    try:
        fin = fecha_hora + timedelta(minutes=duracion)
    except OverflowError:
        raise IntervaloInvalido(
            "El fin del turno está fuera del rango de fechas admitido."
        ) from None
    if repo.existe_superposicion(db, profesional_id, fecha_hora, fin, excluir_turno_id):
        raise ConflictoTurno("El horario se superpone con otro turno de tu agenda.")


def programar_turno(
    db: Session,
    profesional_id: int,
    paciente_id: int,
    fecha_hora: datetime,
    duracion: int,
) -> Turno:
    with _cambio_de_agenda(db, profesional_id):
        paciente = repo.bloquear_paciente_propio(db, paciente_id, profesional_id)
        if paciente is None:
            raise RecursoNoEncontrado("No se encontró el paciente.")
        if not paciente.activo:
            raise ConflictoTurno(
                "No se puede programar un turno para un paciente inactivo."
            )

        _comprobar_disponibilidad(db, profesional_id, fecha_hora, duracion)
        turno = Turno(
            fecha_hora=fecha_hora,
            duracion=duracion,
            estado="programado",
            paciente_id=paciente_id,
        )
        repo.guardar_turno(db, turno)
    return turno


def consultar_turno(db: Session, profesional_id: int, turno_id: int) -> Turno:
    turno = repo.buscar_turno_propio(db, turno_id, profesional_id)
    if turno is None:
        raise RecursoNoEncontrado("No se encontró el turno.")
    return turno


def listar_turnos(db: Session, profesional_id: int) -> list[Turno]:
    return repo.listar_turnos_propios(db, profesional_id)


def modificar_turno(
    db: Session,
    profesional_id: int,
    turno_id: int,
    fecha_hora: datetime | None,
    duracion: int | None,
) -> Turno:
    with _cambio_de_agenda(db, profesional_id):
        turno = consultar_turno(db, profesional_id, turno_id)
        if turno.estado != "programado":
            raise ConflictoTurno("Solo se pueden modificar turnos programados.")

        inicio_nuevo = turno.fecha_hora if fecha_hora is None else fecha_hora
        duracion_nueva = turno.duracion if duracion is None else duracion
        _comprobar_disponibilidad(
            db, profesional_id, inicio_nuevo, duracion_nueva, excluir_turno_id=turno.id
        )
        turno.fecha_hora = inicio_nuevo
        turno.duracion = duracion_nueva
        repo.guardar_turno(db, turno)
    return turno


def cancelar_turno(db: Session, profesional_id: int, turno_id: int) -> Turno:
    with _cambio_de_agenda(db, profesional_id):
        turno = consultar_turno(db, profesional_id, turno_id)
        if turno.estado == "realizado":
            raise ConflictoTurno("No se puede cancelar un turno realizado.")
        if turno.estado != "cancelado":
            turno.estado = "cancelado"
            repo.guardar_turno(db, turno)
    return turno
