/* Detalle de un objeto y formulario para solicitar su recuperación. */

const params = new URLSearchParams(location.search);
const id = params.get("id");

const contenido = document.getElementById("contenido");
const avisos = document.getElementById("avisos");
const seccionSolicitud = document.getElementById("seccion-solicitud");
const formSolicitud = document.getElementById("form-solicitud");
const avisosSolicitud = document.getElementById("avisos-solicitud");
const botonSolicitud = document.getElementById("boton-solicitud");

async function cargar() {
  if (!id) {
    contenido.innerHTML = "";
    mostrarAviso(avisos, "No se indicó qué objeto ver.");
    return;
  }
  try {
    const o = await Api.verObjeto(id);
    pintar(o);
    if (params.get("publicado")) {
      mostrarAviso(avisos, "¡Listo! Tu objeto quedó publicado. Comparte este enlace para que más personas lo vean.", "exito");
      history.replaceState(null, "", `objeto.html?id=${encodeURIComponent(id)}`);
    }
  } catch (error) {
    contenido.innerHTML = "";
    mostrarAviso(avisos, error.message);
  }
}

function pintar(o) {
  document.title = `${o.titulo} · Objetos Perdidos UNAL`;
  const perdido = o.tipo === "perdido";
  const recuperado = o.estado === "recuperado";

  const foto = o.foto_url
    ? `<img src="${escapar(o.foto_url)}" alt="${escapar(o.titulo)}">`
    : `<span class="sin-foto" aria-hidden="true">${iconoCategoria(o.categoria)}</span>`;

  contenido.innerHTML = `
    <article class="detalle">
      <div class="detalle-foto">${foto}</div>
      <div class="detalle-info">
        <div class="chips">
          <span class="chip chip-${escapar(o.tipo)}">${perdido ? "Perdido" : "Encontrado"}</span>
          ${recuperado ? '<span class="chip chip-recuperado">Recuperado</span>' : ""}
        </div>
        <h1>${escapar(o.titulo)}</h1>
        <p class="descripcion">${escapar(o.descripcion)}</p>
        <ul class="datos">
          <li><b>Categoría</b> ${escapar(capitalizar(o.categoria))}</li>
          <li><b>${perdido ? "Se perdió en" : "Se encontró en"}</b> ${escapar(o.lugar)}</li>
          <li><b>Fecha</b> ${escapar(formatearFecha(o.fecha))}</li>
          <li><b>Publicado por</b> ${escapar(o.contacto_nombre)}</li>
        </ul>
        ${recuperado
          ? '<div class="aviso aviso-exito">Este objeto ya fue recuperado por su dueño. 🎉</div>'
          : `<a class="boton boton-primario" href="#seccion-solicitud">${perdido ? "Yo lo encontré" : "Es mío, quiero recuperarlo"}</a>`}
      </div>
    </article>`;

  if (!recuperado) prepararSolicitud(perdido);
}

function prepararSolicitud(perdido) {
  seccionSolicitud.hidden = false;
  document.getElementById("titulo-solicitud").textContent =
    perdido ? "¿Lo encontraste? Avísale al dueño" : "¿Es tuyo? Solicita la recuperación";
  document.getElementById("ayuda-solicitud").textContent = perdido
    ? "Cuéntale dónde lo encontraste y cómo puede recogerlo."
    : "Describe detalles que solo el dueño sabría (marca, contenido, marcas especiales) para comprobar que es tuyo.";
  formSolicitud.elements.mensaje.placeholder = perdido
    ? "Ej.: Lo encontré en la cafetería y lo dejé en la portería del bloque Q."
    : "Ej.: Tiene mi carné a nombre de ... y una tarjeta del banco ...";
}

const mensaje = formSolicitud.elements.mensaje;
const contador = document.getElementById("contador-mensaje");
mensaje.addEventListener("input", () => {
  const n = mensaje.value.trim().length;
  contador.textContent = n < 10 ? `Mínimo 10 caracteres (llevas ${n}).` : `${n} / 1000 caracteres`;
});

formSolicitud.addEventListener("submit", async (e) => {
  e.preventDefault();
  avisosSolicitud.innerHTML = "";

  if (!validarFormulario(formSolicitud, avisosSolicitud)) return;

  const f = formSolicitud.elements;
  const datos = {
    nombre: f.nombre.value.trim(),
    email: f.email.value.trim(),
    mensaje: f.mensaje.value.trim(),
  };
  if (f.telefono.value.trim()) datos.telefono = f.telefono.value.trim();

  botonSolicitud.disabled = true;
  botonSolicitud.textContent = "Enviando...";
  try {
    await Api.pedirRecuperacion(id, datos);
    formSolicitud.innerHTML = `
      <div class="aviso aviso-exito" role="status" style="margin:0">
        <strong>¡Solicitud enviada!</strong><br>
        Quien publicó el objeto revisará tu mensaje y te contactará a <b>${escapar(datos.email)}</b>.
      </div>`;
  } catch (error) {
    mostrarAviso(avisosSolicitud, error.message);
    botonSolicitud.disabled = false;
    botonSolicitud.textContent = "Enviar solicitud";
  }
});

cargar();
