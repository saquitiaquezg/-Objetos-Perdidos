# Backend - Plataforma de Objetos Perdidos

**Responsable:** Santiago · **Tecnologías:** Python 3.12, FastAPI, SQLAlchemy, PostgreSQL, Docker

API REST que permite publicar objetos perdidos o encontrados (con foto), buscarlos y gestionar las solicitudes de recuperación. Al aprobar una solicitud, el objeto pasa automáticamente a "recuperado" y las demás solicitudes de ese objeto se rechazan.

## Estructura

```
api/
├── app/
│   ├── main.py            # Arranque de la API, CORS, fotos y rutas
│   ├── config.py          # Configuración por variables de entorno
│   ├── database.py        # Conexión a la base de datos
│   ├── models.py          # Tablas: objetos y solicitudes
│   ├── schemas.py         # Validación del JSON de entrada y salida
│   └── routers/
│       ├── objetos.py     # Publicar, buscar, ver, cambiar estado, eliminar, estadísticas
│       └── solicitudes.py # Listar, aprobar y rechazar solicitudes
├── tests/test_api.py      # Pruebas automáticas (7)
├── esquema_referencia.sql # Tablas y datos de ejemplo para PostgreSQL
├── Dockerfile
├── requirements.txt
└── requirements-dev.txt   # Dependencias para las pruebas
```

## Cómo correrlo

**Sin Docker (para desarrollar):** usa SQLite, no hace falta instalar PostgreSQL.

```
cd api
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Abrir http://localhost:8000/api/docs para ver y probar todas las rutas.

**Pruebas automáticas:** `python -m pytest -v` (desde la carpeta `api`).

**Solo el contenedor:**

```
docker build -t objetos-api ./api
docker run -p 8000:8000 objetos-api
```

## Variables de entorno

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `DATABASE_URL` | Conexión a la base de datos | `sqlite:///./objetos_perdidos.db` |
| `UPLOAD_DIR` | Carpeta de las fotos | `./uploads` |
| `MAX_FOTO_MB` | Tamaño máximo de cada foto | `5` |
| `CORS_ORIGINS` | Orígenes permitidos, separados por coma | `*` |
| `ZONA_HORARIA` | Zona para calcular la fecha de hoy | `America/Bogota` |

## Contrato de la API (para el frontend - Mariana)

Todas las rutas empiezan por `/api`. Las respuestas son JSON.

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/api/health` | Comprueba que la API está viva |
| GET | `/api/objetos` | Lista objetos. Filtros opcionales: `tipo` (perdido / encontrado), `estado` (activo / recuperado), `categoria`, `q` (texto), `limite`, `desde` |
| GET | `/api/objetos/{id}` | Detalle de un objeto |
| POST | `/api/objetos` | Publica un objeto. **Se envía como formulario (FormData)**, no JSON, porque lleva foto |
| PATCH | `/api/objetos/{id}/estado` | Cambia el estado. JSON: `{"estado": "recuperado"}` |
| DELETE | `/api/objetos/{id}` | Elimina la publicación y su foto |
| POST | `/api/objetos/{id}/solicitudes` | Pide la recuperación. JSON: `{"nombre", "email", "telefono" (opcional), "mensaje"}` |
| GET | `/api/objetos/{id}/solicitudes` | Solicitudes de un objeto |
| GET | `/api/solicitudes` | Todas las solicitudes. Filtro opcional: `estado` |
| PATCH | `/api/solicitudes/{id}` | Resuelve. JSON: `{"estado": "aprobada"}` o `{"estado": "rechazada"}` |
| GET | `/api/estadisticas` | Totales para el tablero |

**Campos para publicar un objeto (FormData):** `tipo` (perdido / encontrado), `titulo`, `descripcion`, `categoria`, `lugar`, `contacto_nombre`, `contacto_email`, `fecha` (opcional, AAAA-MM-DD; por defecto hoy) y `foto` (opcional, JPG, PNG o WEBP de máximo 5 MB).

**Ejemplo de objeto devuelto:**

```json
{
  "id": 5,
  "tipo": "perdido",
  "titulo": "Chaqueta azul",
  "descripcion": "Chaqueta de jean azul talla M",
  "categoria": "ropa",
  "lugar": "Auditorio",
  "fecha": "2026-12-08",
  "contacto_nombre": "Santiago",
  "contacto_email": "santi@unal.edu.co",
  "foto_url": "/api/uploads/aaba5672b7a04a6b80fd6acd82ea1c43.png",
  "estado": "activo",
  "creado_en": "2026-12-08T23:54:19-05:00"
}
```

`foto_url` se usa directo en `<img src="...">`. Si no hay foto, viene `null`.

**Ejemplos con JavaScript:**

```js
// Publicar un objeto con foto (desde un <form id="form-objeto">)
const datos = new FormData(document.getElementById("form-objeto"));
const respuesta = await fetch("/api/objetos", { method: "POST", body: datos });

// Buscar objetos encontrados que digan "billetera"
const lista = await fetch("/api/objetos?tipo=encontrado&q=billetera").then(r => r.json());
// lista.total y lista.objetos

// Enviar una solicitud de recuperación
await fetch(`/api/objetos/${id}/solicitudes`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ nombre, email, mensaje }),
});
```

**Errores:** vienen como `{"detail": "mensaje"}`. Códigos: 404 no existe, 409 ya fue recuperado o resuelto, 413 foto muy pesada, 415 formato de foto no permitido, 422 datos inválidos.

## Lo que necesita el docker-compose (para Alexandra)

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - db_data:/var/lib/postgresql/data
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 10

  api:
    build: ./api
    environment:
      DATABASE_URL: postgresql+psycopg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}
      UPLOAD_DIR: /app/uploads
    volumes:
      - fotos:/app/uploads
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8000:8000"

volumes:
  db_data:
  fotos:
```

Archivo `.env` (no se sube a GitHub; se sube un `.env.example` igual pero con valores de ejemplo):

```
POSTGRES_DB=objetos_perdidos
POSTGRES_USER=objetos
POSTGRES_PASSWORD=cambiar_esta_clave
```

- `esquema_referencia.sql` puede copiarse como `db/init.sql`: crea las tablas y carga 4 objetos de ejemplo para la demo.
- El volumen `fotos` guarda las imágenes aunque se reinicie el contenedor.

**Si el frontend usa Nginx como proxy**, en su configuración:

```nginx
location /api/ {
    proxy_pass http://api:8000;
    client_max_body_size 6m;   # Nginx por defecto solo deja subir 1 MB; sin esto fallan las fotos
}
```
