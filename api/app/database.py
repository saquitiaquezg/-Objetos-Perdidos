"""Conexión a la base de datos con SQLAlchemy."""
import logging
import time
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL

log = logging.getLogger("api.database")

# SQLite necesita este parámetro para usarse desde varios hilos (solo en local).
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Clase base de todos los modelos (tablas)."""


def get_db() -> Generator[Session, None, None]:
    """Entrega una sesión por petición y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def esperar_base_de_datos(intentos: int = 15, espera_segundos: float = 2.0) -> None:
    """Reintenta la conexión mientras PostgreSQL termina de arrancar.

    En Docker Compose el contenedor de la base de datos puede tardar unos
    segundos; así la API no se cae si arranca primero.
    """
    for intento in range(1, intentos + 1):
        try:
            with engine.connect() as conexion:
                conexion.execute(text("SELECT 1"))
            return
        except OperationalError:
            log.warning("Base de datos no disponible (intento %s/%s)", intento, intentos)
            time.sleep(espera_segundos)
    raise RuntimeError("No fue posible conectarse a la base de datos")
