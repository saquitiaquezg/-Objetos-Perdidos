"""Configuración del backend.

Todos los valores se leen de variables de entorno, así no hay contraseñas
escritas en el código. En Docker Compose se definen en el archivo .env.
Si no existen, se usan valores por defecto pensados para probar en local.
"""
import os
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Conexión a la base de datos.
# - En local (sin Docker): SQLite, un archivo que se crea solo.
# - En Docker Compose: PostgreSQL, por ejemplo
#   postgresql+psycopg://usuario:clave@db:5432/objetos_perdidos
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./objetos_perdidos.db")

# Carpeta donde se guardan las fotos subidas.
UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", "./uploads"))

# Tamaño máximo de cada foto, en megabytes.
MAX_FOTO_MB: int = int(os.getenv("MAX_FOTO_MB", "5"))

# Formatos de imagen aceptados (tipo MIME -> extensión del archivo).
TIPOS_FOTO_PERMITIDOS: dict[str, str] = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}

# Orígenes que pueden llamar a la API desde el navegador (CORS).
# "*" permite cualquiera; útil mientras el frontend se desarrolla aparte.
CORS_ORIGINS: list[str] = [
    origen.strip() for origen in os.getenv("CORS_ORIGINS", "*").split(",") if origen.strip()
]

# Zona horaria para calcular "hoy" (en Docker el reloj del contenedor está en UTC).
ZONA_HORARIA = ZoneInfo(os.getenv("ZONA_HORARIA", "America/Bogota"))


def hoy() -> date:
    return datetime.now(ZONA_HORARIA).date()
