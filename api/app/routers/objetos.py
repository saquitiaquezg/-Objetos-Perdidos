"""Rutas para publicar, buscar y administrar objetos perdidos y encontrados."""
import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app import config
from app.database import get_db
from app.models import Objeto, Solicitud
from app.schemas import (
    CambioEstadoObjeto,
    EstadoObjeto,
    Estadisticas,
    ListaObjetos,
    ObjetoSalida,
    SolicitudEntrada,
    SolicitudSalida,
    TipoObjeto,
)

router = APIRouter(prefix="/api", tags=["Objetos"])

DbSesion = Annotated[Session, Depends(get_db)]


def obtener_objeto(db: Session, objeto_id: int) -> Objeto:
    objeto = db.get(Objeto, objeto_id)
    if objeto is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "El objeto no existe")
    return objeto


async def guardar_foto(foto: UploadFile) -> str:
    """Valida la imagen y la guarda con un nombre único. Devuelve ese nombre."""
    extension = config.TIPOS_FOTO_PERMITIDOS.get(foto.content_type or "")
    if extension is None:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "La foto debe ser JPG, PNG o WEBP"
        )
    contenido = await foto.read()
    if len(contenido) > config.MAX_FOTO_MB * 1024 * 1024:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE,
            f"La foto no puede pesar más de {config.MAX_FOTO_MB} MB",
        )
    nombre = f"{uuid.uuid4().hex}{extension}"
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (config.UPLOAD_DIR / nombre).write_bytes(contenido)
    return nombre


def borrar_foto(nombre: str | None) -> None:
    if nombre:
        (config.UPLOAD_DIR / nombre).unlink(missing_ok=True)


@router.get("/objetos", response_model=ListaObjetos, summary="Listar y buscar objetos")
def listar_objetos(
    db: DbSesion,
    tipo: TipoObjeto | None = None,
    estado: EstadoObjeto | None = None,
    categoria: str | None = None,
    q: Annotated[str | None, Query(description="Texto a buscar en título, descripción o lugar")] = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 50,
    desde: Annotated[int, Query(ge=0)] = 0,
):
    consulta = select(Objeto)
    if tipo:
        consulta = consulta.where(Objeto.tipo == tipo)
    if estado:
        consulta = consulta.where(Objeto.estado == estado)
    if categoria:
        consulta = consulta.where(func.lower(Objeto.categoria) == categoria.lower())
    if q:
        patron = f"%{q.strip()}%"
        consulta = consulta.where(
            or_(
                Objeto.titulo.ilike(patron),
                Objeto.descripcion.ilike(patron),
                Objeto.lugar.ilike(patron),
            )
        )

    total = db.scalar(select(func.count()).select_from(consulta.subquery())) or 0
    objetos = db.scalars(
        consulta.order_by(Objeto.creado_en.desc(), Objeto.id.desc()).offset(desde).limit(limite)
    ).all()
    return {"total": total, "objetos": objetos}


@router.get("/objetos/{objeto_id}", response_model=ObjetoSalida, summary="Ver un objeto")
def ver_objeto(objeto_id: int, db: DbSesion):
    return obtener_objeto(db, objeto_id)


@router.post(
    "/objetos",
    response_model=ObjetoSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Publicar un objeto perdido o encontrado (con foto opcional)",
)
async def crear_objeto(
    db: DbSesion,
    tipo: Annotated[TipoObjeto, Form()],
    titulo: Annotated[str, Form(min_length=3, max_length=120)],
    descripcion: Annotated[str, Form(min_length=5, max_length=2000)],
    categoria: Annotated[str, Form(min_length=2, max_length=50)],
    lugar: Annotated[str, Form(min_length=2, max_length=150)],
    contacto_nombre: Annotated[str, Form(min_length=2, max_length=100)],
    contacto_email: Annotated[str, Form(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=150)],
    fecha: Annotated[date | None, Form(description="Día en que se perdió o se encontró")] = None,
    foto: Annotated[UploadFile | None, File(description="Imagen JPG, PNG o WEBP")] = None,
):
    fecha = fecha or config.hoy()
    if fecha > config.hoy():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "La fecha no puede ser futura")

    nombre_foto = await guardar_foto(foto) if foto and foto.filename else None

    objeto = Objeto(
        tipo=tipo,
        titulo=titulo.strip(),
        descripcion=descripcion.strip(),
        categoria=categoria.strip().lower(),
        lugar=lugar.strip(),
        fecha=fecha,
        contacto_nombre=contacto_nombre.strip(),
        contacto_email=contacto_email.strip().lower(),
        foto=nombre_foto,
        estado="activo",
    )
    db.add(objeto)
    db.commit()
    db.refresh(objeto)
    return objeto


@router.patch(
    "/objetos/{objeto_id}/estado",
    response_model=ObjetoSalida,
    summary="Marcar un objeto como recuperado (o volverlo a activo)",
)
def cambiar_estado_objeto(objeto_id: int, cambio: CambioEstadoObjeto, db: DbSesion):
    objeto = obtener_objeto(db, objeto_id)
    objeto.estado = cambio.estado
    db.commit()
    db.refresh(objeto)
    return objeto


@router.delete(
    "/objetos/{objeto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar una publicación y su foto",
)
def eliminar_objeto(objeto_id: int, db: DbSesion):
    objeto = obtener_objeto(db, objeto_id)
    nombre_foto = objeto.foto
    db.delete(objeto)
    db.commit()
    borrar_foto(nombre_foto)


@router.post(
    "/objetos/{objeto_id}/solicitudes",
    response_model=SolicitudSalida,
    status_code=status.HTTP_201_CREATED,
    tags=["Solicitudes"],
    summary="Pedir la recuperación de un objeto",
)
def crear_solicitud(objeto_id: int, datos: SolicitudEntrada, db: DbSesion):
    objeto = obtener_objeto(db, objeto_id)
    if objeto.estado != "activo":
        raise HTTPException(status.HTTP_409_CONFLICT, "Este objeto ya fue recuperado")
    solicitud = Solicitud(
        objeto_id=objeto.id,
        nombre=datos.nombre.strip(),
        email=datos.email.strip().lower(),
        telefono=datos.telefono.strip() if datos.telefono else None,
        mensaje=datos.mensaje.strip(),
        estado="pendiente",
    )
    db.add(solicitud)
    db.commit()
    db.refresh(solicitud)
    return solicitud


@router.get(
    "/objetos/{objeto_id}/solicitudes",
    response_model=list[SolicitudSalida],
    tags=["Solicitudes"],
    summary="Ver las solicitudes de un objeto",
)
def solicitudes_de_objeto(objeto_id: int, db: DbSesion):
    obtener_objeto(db, objeto_id)
    return db.scalars(
        select(Solicitud)
        .where(Solicitud.objeto_id == objeto_id)
        .order_by(Solicitud.creado_en.desc(), Solicitud.id.desc())
    ).all()


@router.get("/estadisticas", response_model=Estadisticas, summary="Cifras para el tablero")
def estadisticas(db: DbSesion):
    def contar_objetos(*condiciones) -> int:
        return db.scalar(select(func.count(Objeto.id)).where(*condiciones)) or 0

    return {
        "objetos_perdidos": contar_objetos(Objeto.tipo == "perdido", Objeto.estado == "activo"),
        "objetos_encontrados": contar_objetos(
            Objeto.tipo == "encontrado", Objeto.estado == "activo"
        ),
        "objetos_recuperados": contar_objetos(Objeto.estado == "recuperado"),
        "solicitudes_pendientes": db.scalar(
            select(func.count(Solicitud.id)).where(Solicitud.estado == "pendiente")
        )
        or 0,
    }
