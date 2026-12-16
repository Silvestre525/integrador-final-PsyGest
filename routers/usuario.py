from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.usuario import Usuario
from routers.dependencias import require_admin
from schemas.usuario import UsuarioEstadoUpdate, UsuarioPublico
from services.usuario import (
    UsuarioNoEncontrado,
    UsuarioNoProfesional,
    actualizar_estado_profesional,
    listar_profesionales,
)

router = APIRouter(
    prefix="/usuarios", tags=["Administración de usuarios"], dependencies=[Depends(require_admin)]
)


@router.get("", response_model=list[UsuarioPublico])
def listar(db: Annotated[Session, Depends(get_db)], activo: bool | None = None) -> list[Usuario]:
    return listar_profesionales(db, activo=activo)


@router.patch("/{usuario_id}/estado", response_model=UsuarioPublico)
def cambiar_estado(
    usuario_id: int, datos: UsuarioEstadoUpdate, db: Annotated[Session, Depends(get_db)]
) -> Usuario:
    try:
        return actualizar_estado_profesional(db, usuario_id, datos.activo)
    except UsuarioNoEncontrado as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from None
    except UsuarioNoProfesional as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from None
