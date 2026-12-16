from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.paciente import Paciente


class HistoriaClinica(Base):
    __tablename__ = "historias_clinicas"

    id: Mapped[int] = mapped_column(primary_key=True)
    antecedentes: Mapped[str | None] = mapped_column(Text)
    motivo_consulta: Mapped[str | None] = mapped_column(Text)
    fecha_apertura: Mapped[date]
    paciente_id: Mapped[int] = mapped_column(ForeignKey("pacientes.id"), unique=True)

    paciente: Mapped["Paciente"] = relationship(back_populates="historia_clinica")
