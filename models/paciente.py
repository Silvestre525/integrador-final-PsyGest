from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base

if TYPE_CHECKING:
    from models.historia_clinica import HistoriaClinica
    from models.paciente_etiqueta import PacienteEtiqueta
    from models.sesion import Sesion
    from models.turno import Turno
    from models.usuario import Usuario


class Paciente(Base):
    __tablename__ = "pacientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    apellido: Mapped[str] = mapped_column(String(100))
    documento: Mapped[str | None] = mapped_column(String(20))
    telefono: Mapped[str | None] = mapped_column(String(30))
    activo: Mapped[bool] = mapped_column(default=True, server_default=true())
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))

    usuario: Mapped["Usuario"] = relationship(back_populates="pacientes")
    historia_clinica: Mapped[Optional["HistoriaClinica"]] = relationship(
        back_populates="paciente", passive_deletes="all"
    )
    sesiones: Mapped[list["Sesion"]] = relationship(
        back_populates="paciente", passive_deletes="all"
    )
    turnos: Mapped[list["Turno"]] = relationship(
        back_populates="paciente", passive_deletes="all"
    )
    pacientes_etiquetas: Mapped[list["PacienteEtiqueta"]] = relationship(
        back_populates="paciente", passive_deletes="all"
    )
