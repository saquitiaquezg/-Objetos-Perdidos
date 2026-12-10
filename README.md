# Objetos-Perdidos

Proyecto final de Tendencias en ASI 2026-2. Plataforma web para la publicación, búsqueda y recuperación de objetos perdidos, utilizando Docker, PostgreSQL, FastAPI y tecnologías web.

# Presentado Por:

Alexandra Castaño Celis
Mariana Laverde
Santiago Felipe Quitiaquez

## 1. Tecnologías utilizadas

- **Frontend:** HTML, CSS y JavaScript.
- **Backend:** Python y FastAPI.
- **Base de datos:** PostgreSQL 16.
- **Contenedores:** Docker y Docker Compose.
- **Servidor web:** Nginx.

## 2. Estructura del proyecto

```text
Objetos-Perdidos/
├── api/
│   ├── app/
│   ├── Dockerfile
│   └── requirements.txt
├── web/
│   ├── css/
│   ├── js/
│   ├── Dockerfile
│   └── nginx.conf
├── db/
│   └── init.sql
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 3. Requisitos previos

Antes de ejecutar el proyecto se necesita:

- Docker Desktop instalado.
- Docker Compose disponible.
- Git instalado.

Se debe iniciar Docker Desktop antes de ejecutar los comandos.

## 4. Configuración del proyecto

Clonar el repositorio:

```bash
git clone https://github.com/saquitiaquezg/-Objetos-Perdidos.git
cd Objetos-Perdidos
```

Crear el archivo `.env` a partir del archivo de ejemplo:

En Git Bash:

```bash
cp .env.example .env
```

El archivo `.env` contiene las variables de configuración de PostgreSQL, frontend y API.

### Variables de entorno

| Variable | Descripción |
|---|---|
| POSTGRES_DB | Nombre de la base de datos |
| POSTGRES_USER | Usuario de PostgreSQL |
| POSTGRES_PASSWORD | Contraseña de PostgreSQL |
| WEB_PORT | Puerto de acceso al frontend |
| MAX_FOTO_MB | Tamaño máximo permitido para fotografías |
| CORS_ORIGINS | Orígenes permitidos para la API |
| ZONA_HORARIA | Zona horaria de la aplicación |

## 5. Ejecución con Docker

Desde la carpeta raíz del proyecto, ejecutar:

```bash
docker compose up --build -d
```

Este comando construye las imágenes y levanta los servicios:

- PostgreSQL.
- API.
- Frontend.

Para comprobar el estado de los contenedores:

```bash
docker compose ps
```

Los servicios deben aparecer en estado `healthy` cuando sus comprobaciones de salud estén superadas.

## 6. Acceso a la aplicación

Una vez iniciados los contenedores, se puede acceder a:

| Servicio | Dirección |
|---|---|
| Frontend | http://localhost:8080 |
| API | http://localhost:8000 |
| Documentación de la API | http://localhost:8000/api/docs |
| Estado de la API | http://localhost:8000/api/health |

## 7. Acceso a PostgreSQL

La base de datos se ejecuta dentro del contenedor `objetos-db`.

Para ingresar a PostgreSQL desde la terminal:

```bash
docker compose exec db psql -U objetos -d objetos_perdidos
```

Comandos útiles dentro de PostgreSQL:

Listar las tablas:

```sql
\dt
```

Consultar los objetos:

```sql
SELECT * FROM objetos;
```

Consultar las solicitudes:

```sql
SELECT * FROM solicitudes;
```

Consultar la estructura de una tabla:

```sql
\d objetos
```

Salir de PostgreSQL:

```sql
\q
```

## 8. Comandos útiles de Docker

Ver los contenedores:

```bash
docker compose ps
```

Consultar los registros de todos los servicios:

```bash
docker compose logs
```

Consultar los registros de la API:

```bash
docker compose logs -f api
```

Consultar los registros de PostgreSQL:

```bash
docker compose logs -f db
```

Detener los servicios:

```bash
docker compose stop
```

Detener y eliminar los contenedores:

```bash
docker compose down
```

**Importante:** los datos de PostgreSQL se almacenan en un volumen persistente. No ejecutar `docker compose down -v` si se desea conservar la información almacenada.

## 9. Inicialización de la base de datos

El archivo `db/init.sql` contiene el esquema y los datos iniciales de la base de datos.

Docker ejecuta este archivo automáticamente cuando PostgreSQL inicializa un volumen de datos nuevo.

Si el volumen ya existe, el script de inicialización no se ejecuta nuevamente.

## 10. Consideraciones

- El archivo `.env` contiene la configuración local y no debe subirse al repositorio.
- El archivo `.env.example` sirve como referencia para los demás integrantes del equipo.
- Las fotografías cargadas se almacenan mediante un volumen persistente.
- Los valores de configuración de desarrollo deben cambiarse antes de utilizar el proyecto en un entorno de producción.
