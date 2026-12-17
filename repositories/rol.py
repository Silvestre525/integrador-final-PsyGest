from sqlalchemy import select
from sqlalchemy.orm import Session

from models.rol import Rol


def buscar_por_nombre(db: Session, nombre: str) -> Rol | None:
    return db.scalar(select(Rol).where(Rol.nombre == nombre))
