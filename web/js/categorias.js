/* Categorías que se ofrecen en los formularios.
   La API guarda la categoría en minúsculas; estas coinciden con los datos de ejemplo
   de api/esquema_referencia.sql. Para agregar una, basta con añadirla aquí. */
const CATEGORIAS = [
  "billeteras",
  "documentos",
  "electrónicos",
  "llaves",
  "ropa",
  "accesorios",
  "útiles",
  "libros",
  "bolsos",
  "otros",
];

/** Llena un <select> con las categorías. */
function llenarCategorias(select) {
  for (const c of CATEGORIAS) {
    const opcion = document.createElement("option");
    opcion.value = c;
    opcion.textContent = c.charAt(0).toUpperCase() + c.slice(1);
    select.appendChild(opcion);
  }
}
