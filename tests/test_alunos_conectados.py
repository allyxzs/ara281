import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from alunos_conectados.core import (analisar, dados_demo, formatar_relatorio,
                                    grafico_svg, mascarar)
from alunos_conectados.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def setUp(self):
        self.a = analisar(dados_demo())

    def test_resumo_demo(self):
        r = self.a["resumo"]
        self.assertEqual((r["turmas"], r["alunos"]), (3, 85))
        self.assertEqual((r["duvidas"], r["abertas"], r["sem_resposta"]), (8, 5, 3))
        self.assertEqual(r["taxa_resolucao_pct"], 37.5)
        self.assertEqual(r["projetos_em_risco"], 2)

    def test_prioridades_por_urgencia(self):
        self.assertEqual([d["id"] for d in self.a["prioridades"]], [2, 5, 8])

    def test_temas_ordenados(self):
        self.assertEqual(self.a["temas"][0], {"tema": "Matemática", "duvidas": 4})

    def test_projetos_risco_e_prazo(self):
        nomes = [p["nome"] for p in self.a["projetos"]]
        self.assertEqual(nomes[0], "Mapa do bairro")
        risco = {p["nome"]: p["risco"] for p in self.a["projetos"]}
        self.assertEqual(risco["Jornal mural digital"], "alto")
        self.assertEqual(risco["Robô seguidor de linha"], "baixo")

    def test_participacao(self):
        self.assertEqual(self.a["participacao"][0]["turma"], "9º A")
        self.assertAlmostEqual(self.a["participacao"][0]["indice"], 5 / 28, places=3)

    def test_mascarar_segredo(self):
        self.assertNotIn("abc123", mascarar("token=abc123 no mural"))
        self.assertNotIn("xyz", mascarar("Bearer xyz segredo"))
        a = analisar({"duvidas": [{"titulo": "senha=hunter2 ajuda",
                                    "resolvida": False, "respostas": 0,
                                    "urgencia": 3}]})
        self.assertNotIn("hunter2", a["prioridades"][0]["titulo"])

    def test_validacao(self):
        with self.assertRaises(ValueError):
            analisar({"duvidas": [{"titulo": "x", "urgencia": 9}]})
        with self.assertRaises(ValueError):
            analisar({"projetos": [{"nome": "x", "progresso": 140}]})
        with self.assertRaises(ValueError):
            analisar({"duvidas": "não é lista"})

    def test_vazio(self):
        a = analisar({})
        self.assertEqual(a["resumo"]["taxa_resolucao_pct"], 0.0)
        self.assertIn("mural em dia", formatar_relatorio(a))

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(analisar(dados_demo()), analisar(dados_demo()))
        self.assertEqual(grafico_svg(self.a), grafico_svg(analisar(dados_demo())))
        self.assertIn("Matemática", grafico_svg(self.a))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode()

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara281", "porta": 2810})

    def test_pagina_e_demo(self):
        self.assertIn("Alunos", self._get("/")[1])
        demo = json.loads(self._get("/api/demo")[1])
        self.assertEqual(demo["resumo"]["alunos"], 85)

    def test_post_analisar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps(dados_demo()).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["resumo"]["abertas"], 5)


if __name__ == "__main__":
    unittest.main()
