from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gerar_redirecionamentos import carregar_manifesto, gerar
from verificar_site import verificar_redirecionamentos


CAMINHO_TESTE = Path("posts/cursos/matematica/calculo/modulo-1/1.2-conjuntos-ap.html")


class RedirecionamentosTests(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        entradas = carregar_manifesto()
        gerar(self.raiz, entradas)
        self.caminho = CAMINHO_TESTE
        self.arquivo = self.raiz / self.caminho
        self.destino = next(e["destino"] for e in entradas if e["caminho_antigo"] == self.caminho.as_posix())

    def alterar(self, antes, depois):
        html = self.arquivo.read_text(encoding="utf-8")
        self.assertIn(antes, html)
        self.arquivo.write_text(html.replace(antes, depois, 1), encoding="utf-8")

    def test_aceita_as_paginas_previstas(self):
        self.assertEqual(verificar_redirecionamentos(self.raiz), [])

    def test_detecta_arquivo_ausente(self):
        self.arquivo.unlink()
        self.assertEqual(
            verificar_redirecionamentos(self.raiz),
            [f"{self.caminho}: arquivo de redirecionamento ausente"],
        )

    def test_detecta_atraso_ou_destino_incorreto_no_refresh(self):
        html = self.arquivo.read_text(encoding="utf-8")
        for alterado in (f'content="1; url={self.destino}"',
                         f'content="0; url={self.destino.lower()}"'):
            with self.subTest(alterado=alterado):
                self.arquivo.write_text(
                    html.replace(f'content="0; url={self.destino}"', alterado),
                    encoding="utf-8",
                )
                erros = verificar_redirecionamentos(self.raiz)
                self.assertEqual(len(erros), 1)
                self.assertIn("meta refresh imediato", erros[0])

    def test_detecta_canonica_incorreta(self):
        self.alterar(f'rel="canonical" href="{self.destino}"',
                     f'rel="canonical" href="{self.destino}.html"')
        erros = verificar_redirecionamentos(self.raiz)
        self.assertEqual(len(erros), 1)
        self.assertIn("URL canônica", erros[0])

    def test_detecta_link_alternativo_incorreto_ou_sem_texto(self):
        html = self.arquivo.read_text(encoding="utf-8")
        for alterado in (html.replace(f'<a href="{self.destino}"',
                                      f'<a href="{self.destino}.html"'),
                         html.replace('>Acesse a aula 1.18-AP — Conjuntos Numéricos no Portal de Cursos</a>',
                                      '></a>')):
            with self.subTest(alteracao=alterado != html):
                self.assertNotEqual(alterado, html)
                self.arquivo.write_text(alterado, encoding="utf-8")
                erros = verificar_redirecionamentos(self.raiz)
                self.assertEqual(len(erros), 1)
                self.assertIn("link alternativo com texto", erros[0])
