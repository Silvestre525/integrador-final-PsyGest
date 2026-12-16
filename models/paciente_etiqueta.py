from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.etiqueta import Etiqueta
    from models.paciente import Paciente


class PacienteEtiqueta(Base):
    __tablename__ = "pacientes_etiquetas"

    paciente_id: Mapped[int] = mapped_column(ForeignKey("pacientes.id"), primary_key=True)
    etiqueta_id: Mapped[int] = mapped_column(ForeignKey("etiquetas.id"), primary_key=True)

    paciente: Mapped["Paciente"] = relationship(back_populates="pacientes_etiquetas")
    etiqueta: Mapped["Etiqueta"] = relationship(back_populates="pacientes_etiquetas")
