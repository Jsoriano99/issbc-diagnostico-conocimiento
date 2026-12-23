"""Prueba el cliente contra un servidor local que responde como la API de Ollama."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from llm_service.ollama_service import OllamaService


@pytest.fixture
def ollama():
    """Servidor de ejemplo. `server.answer` es el texto que "genera" el modelo."""

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, lines):
            self.send_response(status)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.end_headers()
            for line in lines:
                self.wfile.write(json.dumps(line).encode() + b"\n")

        def do_GET(self):
            self._send(200, [{"models": [{"name": "gemma3:latest"}]}])

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.server.prompts.append(body["prompt"])
            if self.server.answer is None:
                self._send(404, [{"error": "model not found"}])
            else:
                text = self.server.answer
                half = len(text) // 2
                self._send(200, [{"response": text[:half]}, {"response": text[half:], "done": True}])

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    server.prompts = []
    server.answer = None
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def service_for(server):
    return OllamaService(base_url=f"http://127.0.0.1:{server.server_port}")


def test_lee_las_hipotesis_del_modelo(ollama):
    ollama.answer = (
        "**HIPÓTESIS:** Pasta térmica seca | **CONFIANZA:** 0.6\n"
        "HIPÓTESIS: Ventilador averiado | CONFIANZA: 85%\n"
    )
    service = service_for(ollama)
    assert service.evaluate_hypotheses(["Sobrecalentamiento"]) == [
        ("Ventilador averiado", 0.85),
        ("Pasta térmica seca", 0.6),
    ]
    assert not service.used_fallback
    assert "- Sobrecalentamiento" in ollama.prompts[0]


def test_lee_el_diagnostico_del_modelo(ollama):
    ollama.answer = (
        "**DIAGNÓSTICO:** Ventilador averiado\nCONFIANZA: 0.9\n"
        "JUSTIFICACIÓN: La temperatura sube.\nRECOMENDACIONES:\n- Limpiarlo\n2. Cambiarlo\n"
    )
    service = service_for(ollama)
    assert service.diagnose(["Sobrecalentamiento"]) == (
        "Ventilador averiado", "La temperatura sube.", ["Limpiarlo", "Cambiarlo"], 0.9
    )
    assert not service.used_fallback


def test_avisa_si_falta_el_modelo(ollama):
    service = service_for(ollama)
    assert service.evaluate_hypotheses(["Sobrecalentamiento"])
    assert service.used_fallback


def test_avisa_si_ollama_no_esta_en_marcha():
    service = OllamaService(base_url="http://127.0.0.1:9")
    assert service.diagnose(["Sobrecalentamiento"])[0]
    assert service.used_fallback
