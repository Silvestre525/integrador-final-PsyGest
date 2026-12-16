from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.paciente import Paciente


class Sesion(Base):
    __tablename__ = "sesiones"

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha: Mapped[date]
    temas: Mapped[str | None] = mapped_column(Text)
    observaciones: Mapped[str | None] = mapped_column(Text)
    evolucion: Mapped[str | None] = mapped_column(Text)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("pacientes.id"))

    paciente: Mapped["Paciente"] = relationship(back_populates="sesiones")
