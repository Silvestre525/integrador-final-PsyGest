from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from models.usuario import Usuario


def buscar_por_email(db: Session, email: str) -> Usuario | None:
    return db.scalar(select(Usuario).where(func.lower(Usuario.email) == email))


def buscar_por_id(db: Session, usuario_id: int) -> Usuario | None:
    consulta = select(Usuario).options(joinedload(Usuario.rol)).where(Usuario.id == usuario_id)
    return db.scalar(consulta)


def listar_por_rol(
    db: Session, nombre_rol: str, activo: bool | None = None
) -> list[Usuario]:
    consulta = (
        select(Usuario)
        .options(joinedload(Usuario.rol))
        .where(Usuario.rol.has(nombre=nombre_rol))
        .order_by(Usuario.id)
    )
    if activo is not None:
        consulta = consulta.where(Usuario.activo == activo)
    return list(db.scalars(consulta))


def guardar_usuario(db: Session, usuario: Usuario) -> None:
    db.add(usuario)
