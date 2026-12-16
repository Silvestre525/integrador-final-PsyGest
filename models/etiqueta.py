from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.paciente_etiqueta import PacienteEtiqueta


class Etiqueta(Base):
    __tablename__ = "etiquetas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)

    pacientes_etiquetas: Mapped[list["PacienteEtiqueta"]] = relationship(
        back_populates="etiqueta", passive_deletes="all"
    )
