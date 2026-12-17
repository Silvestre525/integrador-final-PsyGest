from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models.usuario import Usuario
from repositories.usuario import buscar_por_id
from security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def error_autenticacion() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudo autenticar con las credenciales provistas.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[Session, Depends(get_db)]
) -> Usuario:
    usuario_id = decode_access_token(token)
    if usuario_id is None:
        raise error_autenticacion()

    cuenta = buscar_por_id(db, usuario_id)
    if cuenta is None or not cuenta.activo:
        raise error_autenticacion()
    return cuenta


def require_admin(cuenta: Annotated[Usuario, Depends(get_current_user)]) -> Usuario:
    if cuenta.rol.nombre != "administrador":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Rol no autorizado.")
    return cuenta


def require_professional(cuenta: Annotated[Usuario, Depends(get_current_user)]) -> Usuario:
    if cuenta.rol.nombre != "profesional":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Rol no autorizado.")
    return cuenta
