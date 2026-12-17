from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from database import get_db
from models.turno import Turno
from models.usuario import Usuario
from routers.dependencias import error_autenticacion, require_professional
from schemas.turno import TurnoActualizar, TurnoCrear, TurnoPublico
from services import turno as servicio

router = APIRouter(prefix="/turnos", tags=["Turnos"])
ProfesionalActual = Annotated[Usuario, Depends(require_professional)]
SesionDB = Annotated[Session, Depends(get_db)]
TurnoId = Annotated[int, Path(gt=0, le=2_147_483_647)]


@contextmanager
def _traducir_errores() -> Iterator[None]:
    try:
        yield
    except servicio.RecursoNoEncontrado as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(error)
        ) from None
    except servicio.ConflictoTurno as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(error)
        ) from None
    except servicio.IntervaloInvalido as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)
        ) from None
    except servicio.ProfesionalInactivo:
        raise error_autenticacion() from None


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TurnoPublico)
def programar(datos: TurnoCrear, profesional: ProfesionalActual, db: SesionDB) -> Turno:
    with _traducir_errores():
        return servicio.programar_turno(
            db, profesional.id, datos.paciente_id, datos.fecha_hora, datos.duracion
        )


@router.get("", response_model=list[TurnoPublico])
def listar(profesional: ProfesionalActual, db: SesionDB) -> list[Turno]:
    return servicio.listar_turnos(db, profesional.id)


@router.get("/{turno_id}", response_model=TurnoPublico)
def consultar(turno_id: TurnoId, profesional: ProfesionalActual, db: SesionDB) -> Turno:
    with _traducir_errores():
        return servicio.consultar_turno(db, profesional.id, turno_id)


@router.patch("/{turno_id}", response_model=TurnoPublico)
def modificar(
    turno_id: TurnoId,
    datos: TurnoActualizar,
    profesional: ProfesionalActual,
    db: SesionDB,
) -> Turno:
    with _traducir_errores():
        return servicio.modificar_turno(
            db, profesional.id, turno_id, datos.fecha_hora, datos.duracion
        )


@router.patch("/{turno_id}/cancelar", response_model=TurnoPublico)
def cancelar(turno_id: TurnoId, profesional: ProfesionalActual, db: SesionDB) -> Turno:
    with _traducir_errores():
        return servicio.cancelar_turno(db, profesional.id, turno_id)
