"""Rutas para revisar y resolver las solicitudes de recuperación."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Solicitud
from app.schemas import CambioEstadoSolicitud, EstadoSolicitud, SolicitudSalida

router = APIRouter(prefix="/api/solicitudes", tags=["Solicitudes"])

DbSesion = Annotated[Session, Depends(get_db)]


@router.get("", response_model=list[SolicitudSalida], summary="Listar todas las solicitudes")
def listar_solicitudes(db: DbSesion, estado: EstadoSolicitud | None = None):
    consulta = select(Solicitud)
    if estado:
        consulta = consulta.where(Solicitud.estado == estado)
    return db.scalars(consulta.order_by(Solicitud.creado_en.desc(), Solicitud.id.desc())).all()


@router.patch(
    "/{solicitud_id}",
    response_model=SolicitudSalida,
    summary="Aprobar o rechazar una solicitud",
)
def resolver_solicitud(solicitud_id: int, cambio: CambioEstadoSolicitud, db: DbSesion):
    """Regla de negocio: al aprobar una solicitud, el objeto pasa a 'recuperado'
    y las demás solicitudes pendientes de ese objeto se rechazan."""
    solicitud = db.get(Solicitud, solicitud_id)
    if solicitud is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "La solicitud no existe")
    if solicitud.estado != "pendiente":
        raise HTTPException(status.HTTP_409_CONFLICT, "La solicitud ya fue resuelta")

    solicitud.estado = cambio.estado
    if cambio.estado == "aprobada":
        solicitud.objeto.estado = "recuperado"
        db.execute(
            update(Solicitud)
            .where(
                Solicitud.objeto_id == solicitud.objeto_id,
                Solicitud.id != solicitud.id,
                Solicitud.estado == "pendiente",
            )
            .values(estado="rechazada")
        )
    db.commit()
    db.refresh(solicitud)
    return solicitud
