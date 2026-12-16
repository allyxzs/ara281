"""CLI do ARA 281 — Alunos Conectados."""
from __future__ import annotations

import json
import sys

from . import __version__
from .core import analisar, dados_demo, formatar_relatorio, grafico_svg
from .server import PORTA, servir

AJUDA = """ARA 281 · Alunos Conectados — turmas, dúvidas e projetos entre estudantes

Uso:
  ara281 demo                      mural fictício determinístico (offline)
  ara281 analisar <arquivo.json>   analisa turmas/dúvidas/projetos do arquivo
  ara281 grafico [saida.svg]       gráfico de dúvidas por tema (padrão: stdout)
  ara281 serve                     página local em http://127.0.0.1:2810
  ara281 --version                 versão
"""


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    comando, resto = args[0], args[1:]
    try:
        if comando == "--version":
            print(f"ara281 {__version__}")
        elif comando == "demo":
            print(formatar_relatorio(analisar(dados_demo())), end="")
        elif comando == "analisar":
            if not resto:
                print("uso: ara281 analisar <arquivo.json>", file=sys.stderr)
                return 2
            with open(resto[0], encoding="utf-8") as fh:
                print(formatar_relatorio(analisar(json.load(fh))), end="")
        elif comando == "grafico":
            svg = grafico_svg(analisar(dados_demo()))
            if resto:
                with open(resto[0], "w", encoding="utf-8") as fh:
                    fh.write(svg)
                print(f"gráfico salvo em {resto[0]}")
            else:
                print(svg, end="")
        elif comando == "serve":
            servir(PORTA)
        else:
            print(f"comando desconhecido: {comando}\n{AJUDA}", file=sys.stderr)
            return 2
    except (OSError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
