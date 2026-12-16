from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.usuario import Usuario
from routers.dependencias import error_autenticacion, get_current_user
from schemas.usuario import RegistroUsuario, TokenAcceso, UsuarioPublico
from services.usuario import EmailDuplicado, RolNoConfigurado, iniciar_sesion, registrar_profesional

router = APIRouter(tags=["Autenticación"])
limiter = Limiter(key_func=get_remote_address, storage_uri="memory://")


@router.post("/registro", status_code=status.HTTP_201_CREATED, response_model=UsuarioPublico)
@limiter.limit(f"{settings.registro_requests_per_minute}/minute")
def registro(
    request: Request, datos: RegistroUsuario, db: Annotated[Session, Depends(get_db)]
) -> Usuario:
    try:
        return registrar_profesional(db, datos.email, datos.password.get_secret_value())
    except EmailDuplicado as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from None
    except RolNoConfigurado:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El registro no está disponible en este momento.",
        ) from None
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Revisá el email y la contraseña.",
        ) from None


@router.post("/login", response_model=TokenAcceso)
@limiter.limit(f"{settings.login_requests_per_minute}/minute")
def login(
    request: Request,
    response: Response,
    formulario: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
) -> TokenAcceso:
    token = iniciar_sesion(db, formulario.username, formulario.password)
    if token is None:
        raise error_autenticacion()
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return TokenAcceso(access_token=token)


@router.get("/usuarios/me", response_model=UsuarioPublico)
def perfil(cuenta: Annotated[Usuario, Depends(get_current_user)]) -> Usuario:
    return cuenta
