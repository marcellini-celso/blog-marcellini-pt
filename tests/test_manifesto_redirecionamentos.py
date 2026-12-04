import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import urlsplit

from gerar_redirecionamentos import carregar_manifesto, gerar
from verificar_site import verificar_redirecionamentos


class ManifestoRedirecionamentosTests(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.entradas = carregar_manifesto()

    def carregar(self, entradas):
        arquivo = self.raiz / "manifesto.json"
        arquivo.write_text(json.dumps(entradas, ensure_ascii=False), encoding="utf-8")
        return carregar_manifesto(arquivo)

    def test_gera_exatamente_os_32_caminhos_e_valida_os_htmls(self):
        gerar(self.raiz, self.entradas)
        gerados = {p.relative_to(self.raiz).as_posix() for p in self.raiz.rglob("*.html")}
        self.assertEqual(len(gerados), 32)
        self.assertEqual(gerados, {e["caminho_antigo"] for e in self.entradas})
        self.assertEqual(verificar_redirecionamentos(self.raiz), [])
        for entrada in self.entradas:
            self.assertTrue(entrada["correspondencia"])
            self.assertEqual(entrada["http_verificado"], 200)
            self.assertEqual(entrada["saltos_http"], 0)
            self.assertNotEqual(urlsplit(entrada["url_antiga"]).netloc,
                                urlsplit(entrada["destino"]).netloc)

    def test_rejeita_origem_duplicada(self):
        with self.assertRaisesRegex(ValueError, "Origem duplicada"):
            self.carregar(self.entradas + [self.entradas[0].copy()])

    def test_rejeita_ciclo_para_si_ou_para_outra_origem(self):
        primeira, segunda = self.entradas[:2]
        for url in (primeira["url_antiga"], segunda["url_antiga"]):
            with self.subTest(url=url):
                entradas = [{**primeira, "destino": url}, segunda]
                with self.assertRaisesRegex(ValueError, "Destino deve apontar diretamente"):
                    self.carregar(entradas)

    def test_detecta_html_fora_do_manifesto(self):
        gerar(self.raiz, self.entradas)
        adicional = self.raiz / "posts/cursos/inesperado.html"
        adicional.write_text("<p>Extra</p>", encoding="utf-8")
        self.assertEqual(
            verificar_redirecionamentos(self.raiz),
            ["posts/cursos/inesperado.html: HTML legado sem origem no manifesto"],
        )
