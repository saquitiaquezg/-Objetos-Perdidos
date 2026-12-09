"""Punto de entrada del backend: Plataforma de Objetos Perdidos.

Proyecto final - Tendencias en ASI 2026-2, Universidad Nacional de Colombia, sede Manizales.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import config
from app.database import Base, engine, esperar_base_de_datos
from app.routers import objetos, solicitudes

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def ciclo_de_vida(_: FastAPI):
    """Al arrancar: espera la base de datos, crea las tablas que falten y la carpeta de fotos."""
    esperar_base_de_datos()
    Base.metadata.create_all(bind=engine)  # No borra nada: solo crea lo que no exista.
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="API - Plataforma de Objetos Perdidos",
    description=(
        "Backend para publicar objetos perdidos o encontrados con foto "
        "y gestionar las solicitudes de recuperación."
    ),
    version="1.0.0",
    lifespan=ciclo_de_vida,
    # Bajo /api para que funcionen igual directo o detrás del proxy de Nginx.
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(objetos.router)
app.include_router(solicitudes.router)

# Sirve las fotos subidas en /api/uploads/<nombre-del-archivo>
config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/api/uploads", StaticFiles(directory=config.UPLOAD_DIR), name="uploads")


@app.get("/api/health", tags=["Sistema"], summary="Comprobar que la API está viva")
def health():
    return {"estado": "ok"}
