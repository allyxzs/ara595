"""Testes do ARA 595 — núcleo, demo/grafico determinísticos e servidor."""
import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from bemestar import core, server  # noqa: E402


def p(tipo, minutos, data):
    return {"tipo": tipo, "duracao_min": minutos, "data": data}


class TestPraticas(unittest.TestCase):
    def test_validar_normaliza_tipo_e_duracao(self):
        v = core.validar_pratica(p("  Meditação ", 15.0, "2026-12-15"))
        self.assertEqual(v, {"tipo": "meditação", "duracao_min": 15,
                             "data": "2026-12-15"})

    def test_validar_rejeita_sem_tipo(self):
        with self.assertRaises(core.ErroBemEstar):
            core.validar_pratica(p(" ", 10, "2026-12-15"))

    def test_validar_rejeita_duracao_fora_do_intervalo(self):
        for minutos in (0, -5, 1441, "abc"):
            with self.assertRaises(core.ErroBemEstar):
                core.validar_pratica(p("respiração", minutos, "2026-12-15"))

    def test_validar_rejeita_data_invalida(self):
        with self.assertRaises(core.ErroBemEstar):
            core.validar_pratica(p("respiração", 10, "15/12/2026"))

    def test_resumo_por_tipo_percentuais(self):
        r = core.resumo_praticas([p("meditação", 30, "2026-12-14"),
                                  p("meditação", 10, "2026-12-15"),
                                  p("respiração", 10, "2026-12-15")])
        self.assertEqual(r["total_sessoes"], 3)
        self.assertEqual(r["total_minutos"], 50)
        self.assertEqual(r["dias_ativos"], 2)
        self.assertEqual(r["por_tipo"][0]["tipo"], "meditação")
        self.assertEqual(r["por_tipo"][0]["percentual_minutos"], 80.0)
        self.assertEqual(r["media_min_por_sessao"], 16.7)

    def test_resumo_vazio(self):
        r = core.resumo_praticas([])
        self.assertEqual((r["total_sessoes"], r["por_tipo"]), (0, []))


class TestRotina(unittest.TestCase):
    def test_sequencia_ate_a_referencia(self):
        ps = [p("meditação", 10, f"2026-12-{d:02d}") for d in (12, 13, 14, 15)]
        s = core.sequencia(ps, "2026-12-15")
        self.assertEqual((s["atual_dias"], s["maior_dias"]), (4, 4))

    def test_sequencia_viva_pela_vespera_e_quebrada_depois(self):
        ps = [p("meditação", 10, d) for d in ("2026-12-13", "2026-12-14")]
        self.assertEqual(core.sequencia(ps, "2026-12-15")["atual_dias"], 2)
        self.assertEqual(core.sequencia(ps, "2026-12-16")["atual_dias"], 0)

    def test_maior_sequencia_com_buraco(self):
        ps = [p("meditação", 10, d) for d in
              ("2026-12-01", "2026-12-02", "2026-12-03", "2026-12-10")]
        s = core.sequencia(ps, "2026-12-10")
        self.assertEqual((s["atual_dias"], s["maior_dias"]), (1, 3))

    def test_janela_semanal_inclui_referencia_e_exclui_oitavo_dia(self):
        ps = [p("meditação", 10, "2026-12-08"),   # 8º dia: fora
              p("meditação", 10, "2026-12-09"),   # início da janela
              p("respiração", 5, "2026-12-15")]
        r = core.rotina(ps, "2026-12-15", meta_semanal=2)
        self.assertEqual(r["janela"], {"inicio": "2026-12-09", "fim": "2026-12-15"})
        self.assertEqual((r["sessoes_7d"], r["minutos_7d"], r["dias_ativos_7d"]),
                         (2, 15, 2))
        self.assertTrue(r["meta_atingida"])
        self.assertEqual(len(r["por_dia"]), 7)

    def test_meta_invalida(self):
        with self.assertRaises(core.ErroBemEstar):
            core.rotina([], "2026-12-15", meta_semanal=8)

    def test_equilibrio_igual_e_tipo_unico(self):
        igual = core.equilibrio([p("a", 10, "2026-12-15"), p("b", 10, "2026-12-15")])
        self.assertEqual(igual["indice"], 100.0)
        unico = core.equilibrio([p("a", 10, "2026-12-15")])
        self.assertEqual((unico["indice"], unico["dominante"]), (0.0, "a"))
        desigual = core.equilibrio([p("a", 90, "2026-12-15"), p("b", 10, "2026-12-15")])
        self.assertLess(desigual["indice"], 50.0)
        self.assertEqual(desigual["menos_praticado"], "b")


class TestDiarioEDemo(unittest.TestCase):
    def test_resumo_diario_temas_e_palavras(self):
        r = core.resumo_diario([
            {"data": "2026-12-15", "texto": "um dois três", "temas": ["Atenção", "ritual"]},
            {"data": "2026-12-14", "texto": "quatro palavras aqui sim",
             "temas": ["atenção"]}])
        self.assertEqual(r["total_entradas"], 2)
        self.assertEqual(r["total_palavras"], 7)
        self.assertEqual(r["temas"][0], {"tema": "atenção", "entradas": 2})
        self.assertEqual(r["primeira_data"], "2026-12-14")

    def test_entrada_sem_texto_rejeitada(self):
        with self.assertRaises(core.ErroBemEstar):
            core.validar_entrada({"data": "2026-12-15", "texto": "  "})

    def test_demo_deterministica_com_ressalva(self):
        a, b = core.demo(), core.demo()
        self.assertEqual(a, b)
        self.assertEqual(a["referencia"], "2026-12-15")
        self.assertIn("Não substitui cuidado de saúde", a["ressalva"])
        self.assertEqual(a["praticas"]["total_sessoes"], 20)
        self.assertEqual(a["rotina"]["sequencia"]["atual_dias"], 14)
        self.assertEqual(a["diario"]["total_entradas"], 5)

    def test_analisar_rejeita_formato_errado(self):
        with self.assertRaises(core.ErroBemEstar):
            core.analisar({"praticas": "não é lista"})

    def test_grafico_deterministico(self):
        svg1, svg2 = core.grafico_svg(), core.grafico_svg()
        self.assertEqual(svg1, svg2)
        self.assertIn("ARA 595", svg1)
        self.assertIn("meditação", svg1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), server.fazer_handler())
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(self.base + rota, timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara595", "porta": 5950})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        demo = json.loads(corpo)
        self.assertEqual(demo["agente"], "ara595")
        self.assertIn("dados", demo)
        _, pagina = self._get("/")
        self.assertIn("Esoterismo", pagina)
        self.assertIn("não substitui cuidado de saúde", pagina)
        self.assertIn("caderno", pagina)

    def test_post_analisar_e_erro(self):
        corpo = json.dumps({"praticas": [p("meditação", 10, "2026-12-15")],
                            "diario": [], "referencia": "2026-12-15"}).encode()
        req = urllib.request.Request(self.base + "/api/analisar", data=corpo,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            saida = json.loads(r.read())
        self.assertEqual(saida["praticas"]["total_minutos"], 10)
        ruim = urllib.request.Request(
            self.base + "/api/analisar",
            data=json.dumps({"praticas": [p("", 10, "2026-12-15")]}).encode(),
            headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(ruim, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
