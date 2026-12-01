"""Calculadora web minima (solo libreria estandar, sin instalar nada).

Ejecutar:  python app/server.py   ->  http://localhost:8000
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import calc

STATIC_DIR = Path(__file__).parent / "static"
OPERATIONS = {
    "add": calc.add,
    "subtract": calc.subtract,
    "multiply": calc.multiply,
    "divide": calc.divide,
}


def handle_calc(query):
    """Logica pura (testeable sin red). Devuelve (status_http, dict)."""
    op = query.get("op", [""])[0]
    if op not in OPERATIONS:
        return 400, {"error": f"operacion desconocida: {op!r}"}
    try:
        a = float(query.get("a", [""])[0])
        b = float(query.get("b", [""])[0])
    except ValueError:
        return 400, {"error": "a y b deben ser numeros"}
    try:
        return 200, {"result": OPERATIONS[op](a, b)}
    except ValueError as exc:
        return 400, {"error": str(exc)}


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/calc":
            status, payload = handle_calc(parse_qs(url.query))
            self._send(status, json.dumps(payload).encode(), "application/json")
        elif url.path in ("/", "/index.html"):
            body = (STATIC_DIR / "index.html").read_bytes()
            self._send(200, body, "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def log_message(self, *args):
        pass  # salida limpia en la terminal


def main(port=8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Calculadora en http://localhost:{port}  (Ctrl+C para salir)")
    server.serve_forever()


if __name__ == "__main__":
    # Si el 8000 esta ocupado:  PORT=8001 python app/server.py
    main(int(os.environ.get("PORT", "8000")))
