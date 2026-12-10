/* Página de inicio: estadísticas y búsqueda de objetos. */

const POR_PAGINA = 12;
let desde = 0;
let temporizador = null;

const form = document.getElementById("form-filtros");
const resultados = document.getElementById("resultados");
const resumen = document.getElementById("resumen");
const avisos = document.getElementById("avisos");
const paginacion = document.getElementById("paginacion");

llenarCategorias(document.getElementById("categoria"));

// Si la URL trae filtros (ej. index.html?tipo=encontrado), se aplican al cargar.
const params = new URLSearchParams(location.search);
for (const campo of ["q", "tipo", "categoria", "estado"]) {
  if (params.has(campo)) form.elements[campo].value = params.get(campo);
}

async function cargarEstadisticas() {
  try {
    const e = await Api.estadisticas();
    document.getElementById("est-perdidos").textContent = e.objetos_perdidos;
    document.getElementById("est-encontrados").textContent = e.objetos_encontrados;
    document.getElementById("est-recuperados").textContent = e.objetos_recuperados;
    document.getElementById("est-solicitudes").textContent = e.solicitudes_pendientes;
  } catch {
    // Si fallan las estadísticas, la búsqueda sigue funcionando.
  }
}

function filtrosActuales() {
  return {
    q: form.elements.q.value.trim(),
    tipo: form.elements.tipo.value,
    categoria: form.elements.categoria.value,
    estado: form.elements.estado.value,
  };
}

async function buscar() {
  const filtros = filtrosActuales();
  avisos.innerHTML = "";
  resultados.setAttribute("aria-busy", "true");

  // Guarda los filtros en la URL para poder compartir o recargar la búsqueda.
  const url = new URLSearchParams();
  for (const [k, v] of Object.entries(filtros)) if (v) url.set(k, v);
  if (!filtros.estado) url.set("estado", "");
  history.replaceState(null, "", url.toString() ? "?" + url : location.pathname);

  try {
    const datos = await Api.listarObjetos({ ...filtros, limite: POR_PAGINA, desde });
    pintar(datos, filtros);
  } catch (error) {
    resultados.innerHTML = "";
    resumen.textContent = "";
    paginacion.hidden = true;
    mostrarAviso(avisos, error.message);
  } finally {
    resultados.removeAttribute("aria-busy");
  }
}

function pintar({ total, objetos }, filtros) {
  if (total === 0) {
    resumen.textContent = "";
    const hayFiltros = filtros.q || filtros.tipo || filtros.categoria;
    resultados.innerHTML = `
      <div class="vacio">
        <p><strong>${hayFiltros ? "No hay objetos que coincidan con tu búsqueda." : "Todavía no hay objetos publicados."}</strong></p>
        <p>${hayFiltros ? "Prueba con otras palabras o quita algún filtro." : "Sé el primero en publicar uno."}</p>
        <a class="boton boton-verde" href="publicar.html">Publicar un objeto</a>
      </div>`;
    paginacion.hidden = true;
    return;
  }

  resumen.textContent = `${total} ${total === 1 ? "objeto encontrado" : "objetos encontrados"}`;
  resultados.innerHTML = objetos.map(tarjetaObjeto).join("");

  const paginas = Math.ceil(total / POR_PAGINA);
  paginacion.hidden = paginas <= 1;
  document.getElementById("pagina").textContent = `Página ${desde / POR_PAGINA + 1} de ${paginas}`;
  document.getElementById("anterior").disabled = desde === 0;
  document.getElementById("siguiente").disabled = desde + POR_PAGINA >= total;
}

// Los selects buscan al cambiar; el texto busca cuando se deja de escribir.
form.addEventListener("change", () => { desde = 0; buscar(); });
form.elements.q.addEventListener("input", () => {
  clearTimeout(temporizador);
  temporizador = setTimeout(() => { desde = 0; buscar(); }, 350);
});
form.addEventListener("submit", (e) => { e.preventDefault(); desde = 0; buscar(); });

document.getElementById("anterior").addEventListener("click", () => {
  desde = Math.max(0, desde - POR_PAGINA);
  buscar();
  window.scrollTo({ top: form.offsetTop - 20, behavior: "smooth" });
});
document.getElementById("siguiente").addEventListener("click", () => {
  desde += POR_PAGINA;
  buscar();
  window.scrollTo({ top: form.offsetTop - 20, behavior: "smooth" });
});

cargarEstadisticas();
buscar();
