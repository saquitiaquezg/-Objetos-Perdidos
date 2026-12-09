# Frontend - Plataforma de Objetos Perdidos

**Responsable:** Mariana · **Tecnologías:** HTML, CSS y JavaScript (sin frameworks), Nginx, Docker

Páginas para publicar objetos perdidos o encontrados con foto, buscarlos, ver su detalle y pedir su recuperación. Se conecta a la API siguiendo el "Contrato de la API" de `api/README.md`.

## Páginas

| Página | Qué hace | Rutas de la API que usa |
|---|---|---|
| `index.html` | Portada con estadísticas y búsqueda por texto, tipo, categoría y estado (con paginación) | `GET /api/estadisticas`, `GET /api/objetos` |
| `publicar.html` | Formulario para publicar un objeto con foto (vista previa, arrastrar y soltar, validación de tamaño y formato) | `POST /api/objetos` (FormData) |
| `objeto.html?id=N` | Detalle del objeto y formulario para pedir la recuperación | `GET /api/objetos/{id}`, `POST /api/objetos/{id}/solicitudes` |

## Estructura

```
web/
├── index.html
├── publicar.html
├── objeto.html
├── css/estilos.css
├── js/
│   ├── api.js          # Llamadas a la API, manejo de errores y utilidades
│   ├── categorias.js   # Lista de categorías de los formularios
│   ├── inicio.js       # Búsqueda y estadísticas
│   ├── publicar.js     # Publicar objeto con foto
│   └── objeto.js       # Detalle y solicitud de recuperación
├── nginx.conf          # Sirve la web y reenvía /api/ a la API
└── Dockerfile
```

Todo el texto que viene de la API se escapa antes de mostrarse, para que nadie pueda meter código HTML en una publicación.

## Cómo probarlo sin Docker

El frontend llama a `/api/...` en el mismo servidor, así que en local hace falta algo que sirva la web y reenvíe `/api` a la API. La forma más fácil es usar Docker Compose (abajo). Mientras se desarrolla, también sirve:

1. Levantar la API: `cd api && uvicorn app.main:app --reload` (queda en el puerto 8000).
2. Desde la carpeta `web`, correr el proxy de desarrollo: `python servidor_dev.py` y abrir http://localhost:5500.

## Lo que necesita el docker-compose (para Alexandra)

Agregar este servicio al `docker-compose.yml`:

```yaml
  web:
    build: ./web
    ports:
      - "8080:80"
    depends_on:
      - api
```

Con eso la página queda en **http://localhost:8080**. Nginx reenvía `/api/` al servicio `api` por el nombre `api` y el puerto 8000, así que el servicio de la API debe llamarse `api`. Ya tiene `client_max_body_size 6m` para que se puedan subir fotos de 5 MB.
