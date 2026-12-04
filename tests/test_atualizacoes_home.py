import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from atualizar_ultimos_posts import _lista, atualizar, ultimos_posts
from gerar_posts_json import coletar_posts, extract_post_metadata


class AtualizacoesHomeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        antes = Path.cwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.tmp.name)
        Path("posts").mkdir()

    def post(self, slug, datas):
        fonte = Path("posts") / f"{slug}.qmd"
        fonte.write_text(
            f"---\ntitle: {slug}\ntags: [matemática]\n{datas}\n---\n",
            encoding="utf-8",
        )
        return fonte

    def test_revisao_recente_muda_ordem_preservando_publicacao(self):
        self.post("revisto", "date: 2024-02-04\ndate-modified: '2026-12-03'")
        self.post("novo", "date: 2026-12-02")
        revisto, novo = ultimos_posts(coletar_posts(), tipo="artigos")
        self.assertEqual(revisto["title"], "revisto")
        self.assertEqual(revisto["date"], "2024-02-04")
        self.assertEqual(revisto["date-modified"], "2026-12-03")
        self.assertIn("Atualizado em 03/12/2026", _lista([revisto]))
        self.assertIn("[02/12/2026]", _lista([novo]))
        self.assertNotIn("Atualizado em", _lista([novo]))

    def test_datas_invalidas_ausentes_e_revisao_anterior(self):
        self.post("invalida", "date: 2026-02-03\ndate-modified: 2026-02-30")
        self.post("anterior", "date: 2026-02-04\ndate-modified: 2026-02-02")
        self.post("sem-data", "date: 2026-02-31")
        self.post("sem-metadados-de-data", "")
        self.post("so-revisao", "date-modified: 2026-04-04")
        self.assertEqual(
            [p["title"] for p in ultimos_posts(coletar_posts())],
            ["so-revisao", "anterior", "invalida"],
        )
        self.assertNotIn(
            "date-modified", extract_post_metadata(Path("posts/invalida.qmd"))
        )

    def test_empate_deterministico_mesmo_com_variacao_de_caixa(self):
        self.post("B", "date: 2026-12-02")
        self.post("b", "date: 2026-12-02")
        posts = coletar_posts()
        self.assertEqual(ultimos_posts(posts), ultimos_posts(list(reversed(posts))))

    def test_lancamento_excluido_apenas_da_home_e_seis_posicoes(self):
        livro = self.post("livro-novo", "date: 2026-12-04\nhome-recent: false")
        self.assertIs(extract_post_metadata(livro)["home-recent"], False)
        self.assertEqual(len(coletar_posts()), 1)
        for dia in range(1, 8):
            self.post(f"texto-{dia}", f"date: 2026-11-{dia:02d}")
        indice = Path("index.qmd")
        indice.write_text("<!-- inicio-ultimos-posts -->\n<!-- fim-ultimos-posts -->\n", encoding="utf-8")
        atualizar()
        home = indice.read_text(encoding="utf-8")
        self.assertEqual(home.count("](posts/texto-"), 6)
        self.assertNotIn("](posts/livro-novo.html)", home)
        self.assertNotIn("](posts/texto-1.html)", home)
        self.assertIn("Veja o catálogo de livros", home)
