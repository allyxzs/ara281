"""Servidor local do ARA 281 (somente 127.0.0.1)."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import analisar, dados_demo
from .web import PAGINA

PORTA = 2810


def criar_servidor(porta: int = PORTA) -> ThreadingHTTPServer:
    class Manipulador(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio no terminal
            pass

        def _envia(self, codigo: int, corpo: bytes, tipo: str) -> None:
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, codigo: int, obj: dict) -> None:
            self._envia(codigo, json.dumps(obj, ensure_ascii=False).encode(),
                        "application/json; charset=utf-8")

        def do_GET(self) -> None:
            if self.path == "/":
                self._envia(200, PAGINA.encode(), "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara281", "porta": PORTA})
            elif self.path == "/api/demo":
                self._json(200, analisar(dados_demo()))
            else:
                self._json(404, {"erro": "rota não encontrada"})

        def do_POST(self) -> None:
            if self.path != "/api/analisar":
                self._json(404, {"erro": "rota não encontrada"})
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                self._json(200, analisar(dados))
            except (ValueError, json.JSONDecodeError) as exc:
                self._json(400, {"erro": str(exc)})

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 281 · Alunos Conectados em http://127.0.0.1:{porta} (Ctrl+C para sair)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
