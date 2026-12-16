from datetime import UTC, datetime, timedelta

import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError

from config import settings


def _password_bytes(password: str) -> bytes:
    if not password.strip():
        raise ValueError("La contraseña no puede estar vacía ni contener solo espacios.")

    try:
        password_bytes = password.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("La contraseña debe ser texto válido en UTF-8.") from None
    if len(password_bytes) > 72:
        raise ValueError("La contraseña no puede superar los 72 bytes en UTF-8.")
    return password_bytes


def validate_password(password: str) -> None:
    _password_bytes(password)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_password_bytes(password), bcrypt.gensalt()).decode("ascii")


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return bcrypt.checkpw(_password_bytes(password), stored_hash.encode("ascii"))
    except ValueError:
        return False


def create_access_token(usuario_id: int) -> str:
    expiracion = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode(
        {"sub": str(usuario_id), "exp": expiracion},
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> int | None:
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp"]},
        )
    except (InvalidTokenError, TypeError, ValueError, OverflowError):
        return None

    sujeto = claims["sub"]
    if not (1 <= len(sujeto) <= 10 and sujeto.isascii() and sujeto.isdecimal()):
        return None
    usuario_id = int(sujeto)
    return usuario_id if 0 < usuario_id <= 2_147_483_647 else None
