from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.paciente import Paciente


class Turno(Base):
    __tablename__ = "turnos"
    __table_args__ = (
        CheckConstraint("duracion > 0", name="ck_turnos_duracion_positiva"),
        CheckConstraint(
            "estado IN ('programado', 'cancelado', 'realizado')",
            name="ck_turnos_estado_valido",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    fecha_hora: Mapped[datetime]
    duracion: Mapped[int]
    estado: Mapped[str] = mapped_column(
        String(20), default="programado", server_default="programado"
    )
    paciente_id: Mapped[int] = mapped_column(ForeignKey("pacientes.id"))

    paciente: Mapped["Paciente"] = relationship(back_populates="turnos")
