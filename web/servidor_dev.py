"""Servidor de desarrollo del frontend (solo para probar sin Docker).

Sirve las páginas de esta carpeta y reenvía todo lo que empieza por /api/
a la API en http://localhost:8000, igual que hace Nginx en Docker.

Uso (desde la carpeta web, con la API ya encendida):
    python servidor_dev.py
y abrir http://localhost:5500
"""
import http.server
import os
import urllib.error
import urllib.request

PUERTO = int(os.getenv("PUERTO", "5500"))
API = os.getenv("API_URL", "http://localhost:8000")
CARPETA = os.path.dirname(os.path.abspath(__file__))


class Manejador(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=CARPETA, **kwargs)

    def _reenviar(self):
        largo = int(self.headers.get("Content-Length") or 0)
        cuerpo = self.rfile.read(largo) if largo else None
        cabeceras = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection")}
        peticion = urllib.request.Request(API + self.path, data=cuerpo, headers=cabeceras, method=self.command)
        try:
            respuesta = urllib.request.urlopen(peticion)
        except urllib.error.HTTPError as error:
            respuesta = error
        except urllib.error.URLError:
            self.send_error(502, "La API no responde en " + API)
            return
        datos = respuesta.read()
        self.send_response(respuesta.status)
        for k, v in respuesta.headers.items():
            if k.lower() not in ("transfer-encoding", "connection", "content-length"):
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def _api_o_archivo(self, por_defecto):
        if self.path.startswith("/api/"):
            self._reenviar()
        else:
            por_defecto()

    def do_GET(self):
        self._api_o_archivo(super().do_GET)

    def do_POST(self):
        self._api_o_archivo(lambda: self.send_error(405))

    def do_PATCH(self):
        self._api_o_archivo(lambda: self.send_error(405))

    def do_DELETE(self):
        self._api_o_archivo(lambda: self.send_error(405))


if __name__ == "__main__":
    print(f"Frontend en http://localhost:{PUERTO}  (API: {API})")
    http.server.ThreadingHTTPServer(("", PUERTO), Manejador).serve_forever()
