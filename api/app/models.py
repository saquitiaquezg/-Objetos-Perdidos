"""Modelos: cada clase es una tabla de la base de datos."""
from datetime import date, datetime, timezone

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def ahora() -> datetime:
    return datetime.now(timezone.utc)


class Objeto(Base):
    """Un objeto reportado como perdido o como encontrado."""

    __tablename__ = "objetos"
    __table_args__ = (
        CheckConstraint("tipo IN ('perdido', 'encontrado')", name="ck_objetos_tipo"),
        CheckConstraint("estado IN ('activo', 'recuperado')", name="ck_objetos_estado"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tipo: Mapped[str] = mapped_column(String(20), index=True)
    titulo: Mapped[str] = mapped_column(String(120))
    descripcion: Mapped[str] = mapped_column(Text)
    categoria: Mapped[str] = mapped_column(String(50), index=True)
    lugar: Mapped[str] = mapped_column(String(150))
    fecha: Mapped[date] = mapped_column(Date)
    contacto_nombre: Mapped[str] = mapped_column(String(100))
    contacto_email: Mapped[str] = mapped_column(String(150))
    foto: Mapped[str | None] = mapped_column(String(255), nullable=True)
    estado: Mapped[str] = mapped_column(String(20), default="activo", index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)

    solicitudes: Mapped[list["Solicitud"]] = relationship(
        back_populates="objeto", cascade="all, delete-orphan"
    )

    @property
    def foto_url(self) -> str | None:
        """Ruta pública de la foto, lista para usar en una etiqueta <img>."""
        return f"/api/uploads/{self.foto}" if self.foto else None


class Solicitud(Base):
    """Petición de una persona que dice ser dueña de un objeto (o haberlo encontrado)."""

    __tablename__ = "solicitudes"
    __table_args__ = (
        CheckConstraint(
            "estado IN ('pendiente', 'aprobada', 'rechazada')", name="ck_solicitudes_estado"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    objeto_id: Mapped[int] = mapped_column(
        ForeignKey("objetos.id", ondelete="CASCADE"), index=True
    )
    nombre: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150))
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    mensaje: Mapped[str] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente", index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=ahora)

    objeto: Mapped[Objeto] = relationship(back_populates="solicitudes")
