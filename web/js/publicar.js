/* Página para publicar un objeto perdido o encontrado, con foto opcional.
   Se envía como FormData (no JSON) porque lleva un archivo. */

const MAX_FOTO_MB = 5;
const TIPOS_FOTO = ["image/jpeg", "image/png", "image/webp"];

const form = document.getElementById("form-objeto");
const avisos = document.getElementById("avisos");
const inputFoto = document.getElementById("foto");
const zonaFoto = document.getElementById("zona-foto");
const vistaPrevia = document.getElementById("vista-previa");
const textoFoto = document.getElementById("texto-foto");
const quitarFoto = document.getElementById("quitar-foto");
const botonEnviar = document.getElementById("boton-enviar");

llenarCategorias(document.getElementById("categoria"));

// Fecha: por defecto hoy, y no se permiten fechas futuras.
const hoy = new Date();
const hoyISO = `${hoy.getFullYear()}-${String(hoy.getMonth() + 1).padStart(2, "0")}-${String(hoy.getDate()).padStart(2, "0")}`;
form.elements.fecha.value = hoyISO;
form.elements.fecha.max = hoyISO;

// Si viene ?tipo=encontrado desde la portada, se marca esa opción.
const tipoUrl = new URLSearchParams(location.search).get("tipo");
if (tipoUrl === "encontrado" || tipoUrl === "perdido") {
  form.querySelector(`input[name="tipo"][value="${tipoUrl}"]`).checked = true;
}

// Los textos cambian según si se perdió o se encontró.
function actualizarTextos() {
  const encontrado = form.elements.tipo.value === "encontrado";
  document.getElementById("etiqueta-fecha").textContent = encontrado ? "¿Cuándo lo encontraste?" : "¿Cuándo lo perdiste?";
  document.getElementById("etiqueta-lugar").textContent = encontrado ? "¿Dónde lo encontraste?" : "¿Dónde lo perdiste?";
  document.getElementById("ayuda-descripcion").hidden = !encontrado;
}
form.querySelectorAll('input[name="tipo"]').forEach((r) => r.addEventListener("change", actualizarTextos));
actualizarTextos();

/* ---------- Foto ---------- */

function validarFoto(archivo) {
  if (!TIPOS_FOTO.includes(archivo.type)) return "La foto debe ser JPG, PNG o WEBP.";
  if (archivo.size > MAX_FOTO_MB * 1024 * 1024) return `La foto no puede pesar más de ${MAX_FOTO_MB} MB.`;
  return null;
}

function mostrarVistaPrevia() {
  const archivo = inputFoto.files[0];
  if (!archivo) {
    vistaPrevia.hidden = true;
    vistaPrevia.removeAttribute("src");
    textoFoto.hidden = false;
    quitarFoto.hidden = true;
    return;
  }
  const error = validarFoto(archivo);
  if (error) {
    inputFoto.value = "";
    mostrarAviso(avisos, error);
    mostrarVistaPrevia();
    return;
  }
  avisos.innerHTML = "";
  vistaPrevia.src = URL.createObjectURL(archivo);
  vistaPrevia.hidden = false;
  textoFoto.hidden = true;
  quitarFoto.hidden = false;
}

inputFoto.addEventListener("change", mostrarVistaPrevia);
quitarFoto.addEventListener("click", () => { inputFoto.value = ""; mostrarVistaPrevia(); });

// Arrastrar y soltar la imagen
["dragenter", "dragover"].forEach((ev) =>
  zonaFoto.addEventListener(ev, (e) => { e.preventDefault(); zonaFoto.classList.add("arrastrando"); })
);
["dragleave", "drop"].forEach((ev) =>
  zonaFoto.addEventListener(ev, (e) => { e.preventDefault(); zonaFoto.classList.remove("arrastrando"); })
);
zonaFoto.addEventListener("drop", (e) => {
  if (e.dataTransfer.files.length) {
    inputFoto.files = e.dataTransfer.files;
    mostrarVistaPrevia();
  }
});

/* ---------- Envío ---------- */

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  avisos.innerHTML = "";

  if (!validarFormulario(form, avisos)) return;

  const datos = new FormData(form);
  // Si no se eligió foto, no se manda el campo vacío.
  if (!inputFoto.files.length) datos.delete("foto");

  botonEnviar.disabled = true;
  botonEnviar.textContent = "Publicando...";
  try {
    const objeto = await Api.publicarObjeto(datos);
    location.href = `objeto.html?id=${encodeURIComponent(objeto.id)}&publicado=1`;
  } catch (error) {
    mostrarAviso(avisos, error.message);
    window.scrollTo({ top: 0, behavior: "smooth" });
    botonEnviar.disabled = false;
    botonEnviar.textContent = "Publicar objeto";
  }
});
