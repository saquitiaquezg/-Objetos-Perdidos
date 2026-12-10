/* Funciones compartidas: llamadas a la API y utilidades de la interfaz.
   Todas las rutas siguen el "Contrato de la API" de api/README.md. */

const API = "/api";

/** Hace una petición y devuelve el JSON. Si falla, lanza un Error con el mensaje de la API. */
async function pedir(ruta, opciones = {}) {
  let respuesta;
  try {
    respuesta = await fetch(API + ruta, opciones);
  } catch {
    throw new Error("No se pudo conectar con el servidor. Revisa que la API esté encendida.");
  }
  if (respuesta.status === 204) return null;

  const datos = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    throw new Error(mensajeDeError(respuesta.status, datos));
  }
  return datos;
}

/** Traduce los errores de la API ({"detail": ...}) a un texto claro. */
function mensajeDeError(codigo, datos) {
  const detalle = datos && datos.detail;
  if (typeof detalle === "string") return detalle;
  if (Array.isArray(detalle) && detalle.length) {
    // Errores 422 de validación: [{loc: [..., "campo"], msg: "..."}]
    return detalle
      .map((e) => {
        const campo = Array.isArray(e.loc) ? e.loc[e.loc.length - 1] : "";
        return `${NOMBRES_CAMPOS[campo] || campo}: ${traducirValidacion(e)}`;
      })
      .join(" · ");
  }
  const porCodigo = {
    404: "No encontramos lo que buscas.",
    409: "Este objeto ya fue recuperado.",
    413: "La foto pesa demasiado (máximo 5 MB).",
    415: "La foto debe ser JPG, PNG o WEBP.",
    422: "Revisa los datos del formulario.",
  };
  return porCodigo[codigo] || `Ocurrió un error (${codigo}). Intenta de nuevo.`;
}

const NOMBRES_CAMPOS = {
  tipo: "Tipo",
  titulo: "Título",
  descripcion: "Descripción",
  categoria: "Categoría",
  lugar: "Lugar",
  fecha: "Fecha",
  contacto_nombre: "Nombre",
  contacto_email: "Correo",
  foto: "Foto",
  nombre: "Nombre",
  email: "Correo",
  telefono: "Teléfono",
  mensaje: "Mensaje",
};

function traducirValidacion(e) {
  const ctx = e.ctx || {};
  switch (e.type) {
    case "missing": return "es obligatorio";
    case "string_too_short": return `debe tener al menos ${ctx.min_length} caracteres`;
    case "string_too_long": return `máximo ${ctx.max_length} caracteres`;
    case "string_pattern_mismatch": return "el formato no es válido";
    default: return e.msg || "no es válido";
  }
}

const Api = {
  listarObjetos: (filtros = {}) => {
    const params = new URLSearchParams();
    for (const [clave, valor] of Object.entries(filtros)) {
      if (valor !== "" && valor !== null && valor !== undefined) params.set(clave, valor);
    }
    const qs = params.toString();
    return pedir("/objetos" + (qs ? "?" + qs : ""));
  },
  verObjeto: (id) => pedir(`/objetos/${encodeURIComponent(id)}`),
  publicarObjeto: (formData) => pedir("/objetos", { method: "POST", body: formData }),
  pedirRecuperacion: (id, datos) =>
    pedir(`/objetos/${encodeURIComponent(id)}/solicitudes`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(datos),
    }),
  estadisticas: () => pedir("/estadisticas"),
};

/* ---------- Utilidades de interfaz ---------- */

/** Escapa texto antes de meterlo en HTML (evita que alguien inyecte código en una publicación). */
function escapar(texto) {
  return String(texto ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

/** "2026-12-08" -> "8 de diciembre de 2026" (sin desfases de zona horaria). */
function formatearFecha(iso) {
  if (!iso) return "";
  const [a, m, d] = iso.slice(0, 10).split("-").map(Number);
  return new Date(a, m - 1, d).toLocaleDateString("es-CO", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function capitalizar(texto) {
  const t = String(texto || "");
  return t.charAt(0).toUpperCase() + t.slice(1);
}

/** Ícono simple por categoría, para cuando el objeto no tiene foto. */
function iconoCategoria(categoria) {
  const c = (categoria || "").toLowerCase();
  const iconos = {
    "electrónicos": "🎧", electronicos: "🎧",
    billeteras: "👛", documentos: "🪪", llaves: "🔑",
    ropa: "🧥", "útiles": "📐", utiles: "📐",
    accesorios: "⌚", libros: "📚", bolsos: "🎒",
  };
  return iconos[c] || "📦";
}

/** Tarjeta de un objeto para la lista de resultados. */
function tarjetaObjeto(o) {
  const imagen = o.foto_url
    ? `<img src="${escapar(o.foto_url)}" alt="${escapar(o.titulo)}" loading="lazy">`
    : `<span class="sin-foto" aria-hidden="true">${iconoCategoria(o.categoria)}</span>`;
  const etiquetaEstado =
    o.estado === "recuperado" ? `<span class="chip chip-recuperado">Recuperado</span>` : "";
  return `
    <a class="tarjeta" href="objeto.html?id=${encodeURIComponent(o.id)}">
      <div class="tarjeta-foto">${imagen}</div>
      <div class="tarjeta-cuerpo">
        <div class="chips">
          <span class="chip chip-${escapar(o.tipo)}">${o.tipo === "perdido" ? "Perdido" : "Encontrado"}</span>
          ${etiquetaEstado}
        </div>
        <h3>${escapar(o.titulo)}</h3>
        <p class="meta">📍 ${escapar(o.lugar)}</p>
        <p class="meta">📅 ${escapar(formatearFecha(o.fecha))} · ${escapar(capitalizar(o.categoria))}</p>
      </div>
    </a>`;
}

/** Revisa un formulario antes de enviarlo. Si algo falla, muestra el aviso, enfoca el campo y devuelve false. */
function validarFormulario(form, contenedorAvisos) {
  const campo = form.querySelector("input:invalid, select:invalid, textarea:invalid");
  if (!campo) return true;
  const etiqueta = form.querySelector(`label[for="${campo.id}"]`);
  const nombre = etiqueta
    ? etiqueta.textContent.replace("(opcional)", "").trim()
    : NOMBRES_CAMPOS[campo.name] || campo.name;
  const v = campo.validity;
  let motivo = "no es válido";
  if (v.valueMissing) motivo = "es obligatorio";
  else if (v.tooShort) motivo = `debe tener al menos ${campo.minLength} caracteres (llevas ${campo.value.length})`;
  else if (v.tooLong) motivo = `máximo ${campo.maxLength} caracteres`;
  else if (v.typeMismatch && campo.type === "email") motivo = "escribe un correo válido, como nombre@unal.edu.co";
  else if (v.rangeOverflow) motivo = "no puede ser una fecha futura";
  mostrarAviso(contenedorAvisos, `${nombre}: ${motivo}.`);
  campo.focus();
  return false;
}

/** Muestra un aviso (éxito o error) dentro de un contenedor. */
function mostrarAviso(contenedor, texto, tipo = "error") {
  contenedor.innerHTML = `<div class="aviso aviso-${tipo}" role="alert">${escapar(texto)}</div>`;
}
