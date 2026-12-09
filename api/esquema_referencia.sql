-- =====================================================================
-- Esquema de referencia - Plataforma de Objetos Perdidos (PostgreSQL)
-- Para Alexandra: puede copiarse como db/init.sql en el docker-compose.
--
-- Nota: la API también crea estas tablas sola si no existen, así que este
-- archivo sirve para documentar la base de datos y cargar datos de ejemplo.
-- Si se cambia algo aquí, hay que avisar al backend (api/app/models.py).
-- =====================================================================

CREATE TABLE IF NOT EXISTS objetos (
    id               SERIAL PRIMARY KEY,
    tipo             VARCHAR(20)  NOT NULL,          -- 'perdido' o 'encontrado'
    titulo           VARCHAR(120) NOT NULL,
    descripcion      TEXT         NOT NULL,
    categoria        VARCHAR(50)  NOT NULL,          -- se guarda en minúsculas
    lugar            VARCHAR(150) NOT NULL,
    fecha            DATE         NOT NULL,          -- día en que se perdió o se encontró
    contacto_nombre  VARCHAR(100) NOT NULL,
    contacto_email   VARCHAR(150) NOT NULL,
    foto             VARCHAR(255),                   -- nombre del archivo en la carpeta uploads
    estado           VARCHAR(20)  NOT NULL DEFAULT 'activo',  -- 'activo' o 'recuperado'
    creado_en        TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_objetos_tipo   CHECK (tipo   IN ('perdido', 'encontrado')),
    CONSTRAINT ck_objetos_estado CHECK (estado IN ('activo', 'recuperado'))
);

CREATE TABLE IF NOT EXISTS solicitudes (
    id         SERIAL PRIMARY KEY,
    objeto_id  INTEGER      NOT NULL REFERENCES objetos(id) ON DELETE CASCADE,
    nombre     VARCHAR(100) NOT NULL,
    email      VARCHAR(150) NOT NULL,
    telefono   VARCHAR(30),
    mensaje    TEXT         NOT NULL,                -- por qué el objeto es suyo
    estado     VARCHAR(20)  NOT NULL DEFAULT 'pendiente',  -- 'pendiente', 'aprobada' o 'rechazada'
    creado_en  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_solicitudes_estado CHECK (estado IN ('pendiente', 'aprobada', 'rechazada'))
);

CREATE INDEX IF NOT EXISTS ix_objetos_tipo           ON objetos (tipo);
CREATE INDEX IF NOT EXISTS ix_objetos_estado         ON objetos (estado);
CREATE INDEX IF NOT EXISTS ix_objetos_categoria      ON objetos (categoria);
CREATE INDEX IF NOT EXISTS ix_solicitudes_objeto_id  ON solicitudes (objeto_id);
CREATE INDEX IF NOT EXISTS ix_solicitudes_estado     ON solicitudes (estado);

-- ---------------------------------------------------------------------
-- Datos de ejemplo para la demo (opcional). Solo se cargan la primera vez
-- que se crea el volumen de PostgreSQL.
-- ---------------------------------------------------------------------
INSERT INTO objetos (tipo, titulo, descripcion, categoria, lugar, fecha, contacto_nombre, contacto_email)
VALUES
    ('encontrado', 'Billetera de cuero negra', 'Billetera negra con carné estudiantil y algunas tarjetas.',
     'billeteras', 'Biblioteca, segundo piso', CURRENT_DATE - 2, 'Oficina de Bienestar', 'bienestar@unal.edu.co'),
    ('perdido', 'Audífonos inalámbricos blancos', 'Estuche blanco con un sticker de una montaña.',
     'electrónicos', 'Cafetería central', CURRENT_DATE - 1, 'Laura Gómez', 'laura.gomez@unal.edu.co'),
    ('encontrado', 'Calculadora científica Casio', 'Calculadora fx-570 con el nombre borrado en la tapa.',
     'útiles', 'Aula 205, bloque Q', CURRENT_DATE, 'Pedro Ruiz', 'pedro.ruiz@unal.edu.co'),
    ('perdido', 'Llavero con tres llaves', 'Llavero rojo con forma de corazón y tres llaves.',
     'llaves', 'Parqueadero de motos', CURRENT_DATE, 'Ana Torres', 'ana.torres@unal.edu.co');
