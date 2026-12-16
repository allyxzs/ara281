"""Núcleo do ARA 281 — Alunos Conectados.

Organiza turmas, dúvidas e projetos entre estudantes, tudo local:
prioriza dúvidas abertas sem resposta, aponta projetos em risco de
prazo e mede a participação de cada turma. Nenhum dado sai da máquina.
"""
from __future__ import annotations

import re
from collections import Counter
from copy import deepcopy

DATA_REFERENCIA = "2026-12-16"

_SEGREDO = re.compile(
    r"(?i)\b(token|senha|password|api[_-]?key|segredo)\s*[:=]\s*\S+")
_BEARER = re.compile(r"(?i)\bbearer\s+\S+")
_LONGO = re.compile(r"\b[A-Za-z0-9_\-]{24,}\b")


def mascarar(texto: str) -> str:
    """Mascara segredos que porventura apareçam em títulos/textos."""
    texto = _SEGREDO.sub(lambda m: f"{m.group(1)}=•••", str(texto))
    texto = _BEARER.sub("Bearer •••", texto)
    return _LONGO.sub("•••", texto)


def dados_demo() -> dict:
    """Turma fictícia fixa, para demo determinística offline."""
    return deepcopy({
        "turmas": [
            {"nome": "9º A", "alunos": 28},
            {"nome": "9º B", "alunos": 26},
            {"nome": "1º EM", "alunos": 31},
        ],
        "duvidas": [
            {"id": 1, "turma": "9º A", "autor": "Lia", "tema": "Matemática",
             "titulo": "Como isolar o x na equação do 2º grau?",
             "resolvida": True, "respostas": 4, "urgencia": 2},
            {"id": 2, "turma": "9º A", "autor": "Rui", "tema": "Matemática",
             "titulo": "Bhaskara quando o delta é negativo?",
             "resolvida": False, "respostas": 0, "urgencia": 5},
            {"id": 3, "turma": "9º B", "autor": "Mia", "tema": "Ciências",
             "titulo": "Diferença entre mitose e meiose no resumo",
             "resolvida": False, "respostas": 2, "urgencia": 3},
            {"id": 4, "turma": "1º EM", "autor": "Teo", "tema": "História",
             "titulo": "Linha do tempo da Era Vargas para a prova",
             "resolvida": True, "respostas": 6, "urgencia": 1},
            {"id": 5, "turma": "9º B", "autor": "Ana", "tema": "Matemática",
             "titulo": "Frações equivalentes sem calculadora",
             "resolvida": False, "respostas": 0, "urgencia": 4},
            {"id": 6, "turma": "1º EM", "autor": "Ivo", "tema": "Português",
             "titulo": "Crase antes de nome de cidade: quando usa?",
             "resolvida": False, "respostas": 1, "urgencia": 2},
            {"id": 7, "turma": "9º A", "autor": "Sol", "tema": "Ciências",
             "titulo": "Montagem do circuito em série da feira",
             "resolvida": True, "respostas": 3, "urgencia": 2},
            {"id": 8, "turma": "1º EM", "autor": "Bia", "tema": "Matemática",
             "titulo": "Função afim: ler o gráfico sem decorar fórmula",
             "resolvida": False, "respostas": 0, "urgencia": 3},
        ],
        "projetos": [
            {"nome": "Horta da escola", "turma": "9º A", "membros": 5,
             "progresso": 80, "prazo_dias": 6},
            {"nome": "Jornal mural digital", "turma": "9º B", "membros": 4,
             "progresso": 35, "prazo_dias": 4},
            {"nome": "Robô seguidor de linha", "turma": "1º EM", "membros": 6,
             "progresso": 55, "prazo_dias": 12},
            {"nome": "Clube de leitura em áudio", "turma": "9º B", "membros": 3,
             "progresso": 20, "prazo_dias": 3},
            {"nome": "Mapa do bairro", "turma": "9º A", "membros": 4,
             "progresso": 95, "prazo_dias": 2},
        ],
    })


def _validar(dados: dict) -> None:
    if not isinstance(dados, dict):
        raise ValueError("entrada deve ser um objeto JSON")
    for chave in ("turmas", "duvidas", "projetos"):
        if chave in dados and not isinstance(dados[chave], list):
            raise ValueError(f"'{chave}' deve ser uma lista")
    for d in dados.get("duvidas", []):
        if not isinstance(d, dict) or "titulo" not in d:
            raise ValueError("cada dúvida precisa de 'titulo'")
        urg = d.get("urgencia", 1)
        if not isinstance(urg, (int, float)) or not 1 <= urg <= 5:
            raise ValueError("urgencia da dúvida deve ficar entre 1 e 5")
    for p in dados.get("projetos", []):
        if not isinstance(p, dict) or "nome" not in p:
            raise ValueError("cada projeto precisa de 'nome'")
        prog = p.get("progresso", 0)
        if not isinstance(prog, (int, float)) or not 0 <= prog <= 100:
            raise ValueError("progresso do projeto deve ficar entre 0 e 100")


def analisar(dados: dict) -> dict:
    """Resume o mural: dúvidas, temas, projetos em risco e participação."""
    _validar(dados)
    turmas = dados.get("turmas", [])
    duvidas = dados.get("duvidas", [])
    projetos = dados.get("projetos", [])

    abertas = [d for d in duvidas if not d.get("resolvida")]
    resolvidas = [d for d in duvidas if d.get("resolvida")]
    sem_resposta = sorted(
        (d for d in abertas if int(d.get("respostas", 0)) == 0),
        key=lambda d: (-int(d.get("urgencia", 1)), int(d.get("id", 0))))

    temas = Counter(str(d.get("tema", "Geral")) for d in duvidas)
    temas_ordenados = [
        {"tema": t, "duvidas": n}
        for t, n in sorted(temas.items(), key=lambda kv: (-kv[1], kv[0]))]

    def risco(p: dict) -> str:
        prazo = int(p.get("prazo_dias", 999))
        prog = float(p.get("progresso", 0))
        if prazo <= 7 and prog < 50:
            return "alto"
        if prazo <= 7 and prog < 80:
            return "médio"
        return "baixo"

    projetos_out = sorted(
        ({"nome": mascarar(p["nome"]), "turma": p.get("turma", "—"),
          "membros": int(p.get("membros", 0)),
          "progresso": float(p.get("progresso", 0)),
          "prazo_dias": int(p.get("prazo_dias", 999)),
          "risco": risco(p)} for p in projetos),
        key=lambda p: (p["prazo_dias"], p["progresso"], p["nome"]))

    participacao = []
    for t in turmas:
        nome = str(t.get("nome", "—"))
        nd = sum(1 for d in duvidas if d.get("turma") == nome)
        np_ = sum(1 for p in projetos if p.get("turma") == nome)
        alunos = int(t.get("alunos", 0))
        participacao.append({
            "turma": nome, "alunos": alunos, "duvidas": nd, "projetos": np_,
            "indice": round((nd + np_) / alunos, 3) if alunos else 0.0})
    participacao.sort(key=lambda x: (-x["indice"], x["turma"]))

    total = len(duvidas)
    return {
        "data_referencia": DATA_REFERENCIA,
        "resumo": {
            "turmas": len(turmas),
            "alunos": sum(int(t.get("alunos", 0)) for t in turmas),
            "duvidas": total,
            "abertas": len(abertas),
            "resolvidas": len(resolvidas),
            "sem_resposta": len(sem_resposta),
            "taxa_resolucao_pct": round(100 * len(resolvidas) / total, 1) if total else 0.0,
            "projetos": len(projetos),
            "projetos_em_risco": sum(1 for p in projetos_out if p["risco"] == "alto"),
        },
        "prioridades": [
            {"id": d.get("id"), "turma": d.get("turma", "—"),
             "autor": mascarar(d.get("autor", "—")),
             "tema": d.get("tema", "Geral"),
             "titulo": mascarar(d["titulo"]),
             "urgencia": int(d.get("urgencia", 1))}
            for d in sem_resposta],
        "temas": temas_ordenados,
        "projetos": projetos_out,
        "participacao": participacao,
    }


def formatar_relatorio(a: dict) -> str:
    r = a["resumo"]
    linhas = [
        f"Alunos Conectados — mural de {a['data_referencia']}",
        f"Turmas: {r['turmas']} · alunos: {r['alunos']} · "
        f"dúvidas: {r['duvidas']} ({r['abertas']} abertas, "
        f"{r['sem_resposta']} sem resposta)",
        f"Taxa de resolução: {r['taxa_resolucao_pct']:.1f}% · "
        f"projetos: {r['projetos']} ({r['projetos_em_risco']} em risco alto)",
        "",
        "Responder primeiro (abertas, sem resposta, por urgência):",
    ]
    if a["prioridades"]:
        for d in a["prioridades"]:
            linhas.append(
                f"  [urgência {d['urgencia']}] {d['turma']} · {d['tema']} — "
                f"{d['titulo']} ({d['autor']})")
    else:
        linhas.append("  nenhuma — mural em dia 🎉")
    linhas += ["", "Projetos (por prazo):"]
    for p in a["projetos"]:
        linhas.append(
            f"  {p['nome']} ({p['turma']}): {p['progresso']:.0f}% · "
            f"prazo em {p['prazo_dias']}d · risco {p['risco']}")
    linhas += ["", "Participação por turma (dúvidas+projetos por aluno):"]
    for t in a["participacao"]:
        linhas.append(
            f"  {t['turma']}: índice {t['indice']:.3f} "
            f"({t['duvidas']} dúvidas, {t['projetos']} projetos, {t['alunos']} alunos)")
    return "\n".join(linhas) + "\n"


def grafico_svg(a: dict) -> str:
    """Barras determinísticas: dúvidas por tema."""
    temas = a["temas"] or [{"tema": "—", "duvidas": 0}]
    maximo = max(t["duvidas"] for t in temas) or 1
    altura = 90 + 44 * len(temas)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{altura}" '
        f'viewBox="0 0 720 {altura}" font-family="sans-serif">',
        f'<rect width="720" height="{altura}" rx="18" fill="#171233"/>',
        '<text x="28" y="40" fill="#f4f2ff" font-size="20" font-weight="700">'
        'Dúvidas por tema — Alunos Conectados</text>',
        '<text x="28" y="62" fill="#a5a0d8" font-size="13">'
        f'mural fictício de {a["data_referencia"]} · ARA 281</text>',
    ]
    for i, t in enumerate(temas):
        y = 84 + 44 * i
        largura = int(430 * t["duvidas"] / maximo)
        cor = "#b6f09c" if i == 0 else "#818cf8"
        partes.append(f'<text x="28" y="{y + 16}" fill="#e6e3ff" font-size="14">{t["tema"]}</text>')
        partes.append(f'<rect x="170" y="{y}" width="{largura}" height="22" rx="11" fill="{cor}"/>')
        partes.append(f'<text x="{182 + largura}" y="{y + 16}" fill="#f4f2ff" '
                      f'font-size="14" font-weight="700">{t["duvidas"]}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
