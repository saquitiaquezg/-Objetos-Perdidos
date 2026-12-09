"""Esquemas: definen y validan el JSON que entra y sale de la API."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TipoObjeto = Literal["perdido", "encontrado"]
EstadoObjeto = Literal["activo", "recuperado"]
EstadoSolicitud = Literal["pendiente", "aprobada", "rechazada"]

PATRON_EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class ObjetoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo: TipoObjeto
    titulo: str
    descripcion: str
    categoria: str
    lugar: str
    fecha: date
    contacto_nombre: str
    contacto_email: str
    foto_url: str | None
    estado: EstadoObjeto
    creado_en: datetime


class ListaObjetos(BaseModel):
    total: int
    objetos: list[ObjetoSalida]


class CambioEstadoObjeto(BaseModel):
    estado: EstadoObjeto


class SolicitudEntrada(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=PATRON_EMAIL, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    mensaje: str = Field(
        min_length=10,
        max_length=1000,
        description="Detalles que prueban que el objeto es suyo (color, marca, contenido...)",
    )


class SolicitudSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    objeto_id: int
    nombre: str
    email: str
    telefono: str | None
    mensaje: str
    estado: EstadoSolicitud
    creado_en: datetime


class CambioEstadoSolicitud(BaseModel):
    estado: Literal["aprobada", "rechazada"]


class Estadisticas(BaseModel):
    objetos_perdidos: int
    objetos_encontrados: int
    objetos_recuperados: int
    solicitudes_pendientes: int
