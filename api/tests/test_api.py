"""Pruebas automáticas del backend.

Usan una base SQLite y una carpeta de fotos temporales, así no tocan datos reales.
Ejecutar desde la carpeta api/ con:  python -m pytest -v
"""
import os
import tempfile

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{_tmp}/prueba.db")
os.environ["UPLOAD_DIR"] = f"{_tmp}/uploads"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

PNG_MINIMO = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f"
    b"\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00"
    b"\x00IEND\xaeB`\x82"
)


@pytest.fixture(scope="module")
def cliente():
    with TestClient(app) as c:
        yield c


def publicar(cliente, **cambios):
    datos = {
        "tipo": "encontrado",
        "titulo": "Billetera negra",
        "descripcion": "Billetera de cuero negra con documentos",
        "categoria": "Billeteras",
        "lugar": "Biblioteca, segundo piso",
        "contacto_nombre": "Laura Gómez",
        "contacto_email": "laura@unal.edu.co",
        "fecha": "2026-12-01",
    }
    datos.update(cambios)
    return cliente.post("/api/objetos", data=datos)


def test_health(cliente):
    assert cliente.get("/api/health").json() == {"estado": "ok"}


def test_publicar_con_foto_y_verla(cliente):
    datos = {
        "tipo": "perdido",
        "titulo": "Audífonos blancos",
        "descripcion": "Audífonos inalámbricos en estuche blanco",
        "categoria": "Electrónicos",
        "lugar": "Cafetería",
        "contacto_nombre": "Pedro Ruiz",
        "contacto_email": "pedro@unal.edu.co",
    }
    r = cliente.post(
        "/api/objetos", data=datos, files={"foto": ("foto.png", PNG_MINIMO, "image/png")}
    )
    assert r.status_code == 201, r.text
    objeto = r.json()
    assert objeto["estado"] == "activo"
    assert objeto["categoria"] == "electrónicos"
    assert objeto["foto_url"].startswith("/api/uploads/")
    assert cliente.get(objeto["foto_url"]).content == PNG_MINIMO


def test_rechaza_archivo_que_no_es_imagen(cliente):
    r = cliente.post(
        "/api/objetos",
        data={
            "tipo": "perdido", "titulo": "Llaves", "descripcion": "Llavero rojo",
            "categoria": "llaves", "lugar": "Bloque Q", "contacto_nombre": "Ana",
            "contacto_email": "ana@unal.edu.co",
        },
        files={"foto": ("virus.exe", b"MZ...", "application/octet-stream")},
    )
    assert r.status_code == 415


def test_valida_datos(cliente):
    assert publicar(cliente, tipo="robado").status_code == 422
    assert publicar(cliente, contacto_email="sin-arroba").status_code == 422
    assert publicar(cliente, fecha="2999-01-01").status_code == 422


def test_buscar_y_filtrar(cliente):
    publicar(cliente, titulo="Cuaderno de termodinámica", categoria="Útiles", lugar="Aula 999")
    assert cliente.get("/api/objetos", params={"q": "termodinámica"}).json()["total"] == 1
    assert cliente.get("/api/objetos", params={"q": "aula 999"}).json()["total"] == 1
    encontrados = cliente.get("/api/objetos", params={"tipo": "encontrado"}).json()
    assert all(o["tipo"] == "encontrado" for o in encontrados["objetos"])
    assert cliente.get("/api/objetos/99999").status_code == 404


def test_flujo_completo_de_recuperacion(cliente):
    objeto = publicar(cliente, titulo="Calculadora Casio").json()
    solicitud = {
        "nombre": "Mario",
        "email": "mario@unal.edu.co",
        "mensaje": "Es mía, tiene mi nombre grabado atrás",
    }
    r1 = cliente.post(f"/api/objetos/{objeto['id']}/solicitudes", json=solicitud)
    r2 = cliente.post(
        f"/api/objetos/{objeto['id']}/solicitudes",
        json={**solicitud, "nombre": "Otra persona"},
    )
    assert r1.status_code == r2.status_code == 201
    assert cliente.get("/api/estadisticas").json()["solicitudes_pendientes"] >= 2

    aprobada = cliente.patch(f"/api/solicitudes/{r1.json()['id']}", json={"estado": "aprobada"})
    assert aprobada.json()["estado"] == "aprobada"
    assert cliente.get(f"/api/objetos/{objeto['id']}").json()["estado"] == "recuperado"

    # La otra solicitud se rechaza sola y ya no se aceptan nuevas.
    estados = {s["id"]: s["estado"] for s in
               cliente.get(f"/api/objetos/{objeto['id']}/solicitudes").json()}
    assert estados[r2.json()["id"]] == "rechazada"
    nueva = cliente.post(f"/api/objetos/{objeto['id']}/solicitudes", json=solicitud)
    assert nueva.status_code == 409
    repetida = cliente.patch(f"/api/solicitudes/{r1.json()['id']}", json={"estado": "rechazada"})
    assert repetida.status_code == 409


def test_eliminar_objeto(cliente):
    objeto = publicar(cliente, titulo="Sombrilla azul").json()
    assert cliente.delete(f"/api/objetos/{objeto['id']}").status_code == 204
    assert cliente.get(f"/api/objetos/{objeto['id']}").status_code == 404
