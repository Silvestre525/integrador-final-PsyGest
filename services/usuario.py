from secrets import token_urlsafe

from email_validator import EmailNotValidError, validate_email
from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.usuario import Usuario
from repositories import rol, usuario
from security import create_access_token, hash_password, validate_password, verify_password

# Iguala el trabajo de bcrypt para un email registrado o inexistente.
_HASH_DE_PRUEBA = hash_password(token_urlsafe(32))


class ErrorCreacionAdministrador(ValueError):
    """No se cumplen las condiciones para crear el administrador."""


class EmailDuplicado(ValueError):
    """El email ya está en uso."""


class RolNoConfigurado(RuntimeError):
    """Falta un rol requerido por la operación."""


class UsuarioNoEncontrado(LookupError):
    """No existe el usuario solicitado."""


class UsuarioNoProfesional(ValueError):
    """La operación solo se permite sobre profesionales."""


def _normalizar_email(email: str) -> str:
    try:
        return validate_email(email.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        raise ValueError("El email no es válido.") from None


def _crear_usuario(
    db: Session, email: str, password: str, *, nombre_rol: str, activo: bool
) -> Usuario:
    email = _normalizar_email(email)
    validate_password(password)

    # Las consultas pueden haber abierto una transacción por autobegin.
    # Este service cierra la transacción de la operación, sin abrir otra encima.
    try:
        if usuario.buscar_por_email(db, email) is not None:
            raise EmailDuplicado("El email ya está registrado.")

        rol_usuario = rol.buscar_por_nombre(db, nombre_rol)
        if rol_usuario is None:
            raise RolNoConfigurado(f"No existe el rol {nombre_rol}. Ejecutá alembic upgrade head.")

        nuevo_usuario = Usuario(
            email=email,
            password_hash=hash_password(password),
            activo=activo,
            rol=rol_usuario,
        )
        usuario.guardar_usuario(db, nuevo_usuario)
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if (
            isinstance(error.orig, UniqueViolation)
            and error.orig.diag.constraint_name == "usuarios_email_key"
        ):
            raise EmailDuplicado("El email ya está registrado.") from None
        raise
    except Exception:
        db.rollback()
        raise

    return nuevo_usuario


def crear_administrador(db: Session, email: str, password: str) -> Usuario:
    try:
        return _crear_usuario(db, email, password, nombre_rol="administrador", activo=True)
    except (ValueError, RolNoConfigurado) as error:
        raise ErrorCreacionAdministrador(str(error)) from None


def registrar_profesional(db: Session, email: str, password: str) -> Usuario:
    return _crear_usuario(db, email, password, nombre_rol="profesional", activo=False)


def iniciar_sesion(db: Session, email: str, password: str) -> str | None:
    try:
        email_normalizado = _normalizar_email(email)
    except ValueError:
        email_normalizado = None

    cuenta = usuario.buscar_por_email(db, email_normalizado) if email_normalizado else None
    hash_almacenado = cuenta.password_hash if cuenta else _HASH_DE_PRUEBA
    password_valida = verify_password(password, hash_almacenado)
    if cuenta is None or not password_valida or not cuenta.activo:
        return None

    return create_access_token(cuenta.id)


def listar_profesionales(db: Session, activo: bool | None = None) -> list[Usuario]:
    return usuario.listar_por_rol(db, "profesional", activo=activo)


def actualizar_estado_profesional(db: Session, usuario_id: int, activo: bool) -> Usuario:
    try:
        cuenta = usuario.buscar_por_id(db, usuario_id)
        if cuenta is None:
            raise UsuarioNoEncontrado("No se encontró el usuario.")
        if cuenta.rol.nombre != "profesional":
            raise UsuarioNoProfesional("Solo se pueden modificar cuentas profesionales.")
        if cuenta.activo == activo:
            return cuenta

        cuenta.activo = activo
        usuario.guardar_usuario(db, cuenta)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return cuenta
