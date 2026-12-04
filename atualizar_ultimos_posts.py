"""Atualiza os artigos e as aulas recentes a partir das datas dos posts."""
from pathlib import Path
import re
from gerar_posts_json import coletar_posts, data_iso

def _ordem_natural(caminho):
    return tuple((p.isdigit(), int(p) if p.isdigit() else p.lower())
                 for p in re.split(r"(\d+)", caminho))

def _data_editorial(post):
    publicada = data_iso(post.get("date"))
    revisada = data_iso(post.get("date-modified"))
    if revisada and (publicada is None or revisada >= publicada):
        return revisada, True
    return publicada, False

def ultimos_posts(posts, quantidade=15, tipo=None):
    if tipo not in (None, "artigos", "aulas"):
        raise ValueError("Tipo de publicação inválido")
    candidates = [post for post in posts if _data_editorial(post)[0]
                  and Path(post["href"]).name != "index.html"
                  and not Path(post["href"]).name.startswith("guia-")
                  and not post["href"].endswith("-estatico.html")]
    if tipo is not None:
        candidates = [p for p in candidates
                      if p["href"].startswith("posts/cursos/") == (tipo == "aulas")]
    return sorted(candidates, key=lambda p: (_data_editorial(p)[0], _ordem_natural(p["href"]), p["href"]),
                  reverse=True)[:quantidade]

def _area(post):
    path = post["href"]
    if "/programacao/ia/" in path:
        return "Inteligência Artificial"
    for pasta, nome in (("matematica", "Matemática"), ("estatistica", "Estatística"),
                        ("fisica", "Física"), ("programacao", "Programação"),
                        ("pessoal", "Blog Pessoal"), ("biografias", "Biografias")):
        if f"/{pasta}/" in path:
            return nome
    return "Blog"

def _lista(posts):
    if not posts:
        return "Novas leituras em preparação."
    entries = []
    for post in posts:
        title = post["title"].replace("[", "\\[").replace("]", "\\]")
        data, revisado = _data_editorial(post)
        rotulo = ("Atualizado em " if revisado else "") + data.strftime("%d/%m/%Y")
        entries.append(f'- [{title}]({post["href"]})' + chr(92) + '\n'
                       f'  [{_area(post)}]{{.home-topic}} · [{rotulo}]{{.home-date}}')
    return "\n\n".join(entries)

def atualizar():
    index = Path("index.qmd")
    content = index.read_text(encoding="utf-8")
    start, end = "<!-- inicio-ultimos-posts -->", "<!-- fim-ultimos-posts -->"
    if content.count(start) != 1 or content.count(end) != 1 or content.index(start) > content.index(end):
        raise ValueError("Marcadores de últimos posts ausentes, duplicados ou invertidos")
    posts = coletar_posts()
    if not ultimos_posts(posts):
        raise ValueError("Nenhum post datado encontrado; índice preservado")
    articles = ultimos_posts(
        [post for post in posts if post.get("home-recent") is not False],
        quantidade=6, tipo="artigos",
    )
    panels = (
        ':::::: {.home-updates}\n\n'
        '::: {.home-update-panel}\n\n'
        '### 📝 Artigos recentes e atualizados {#artigos-recentes}\n\n'
        + _lista(articles)
        + '\n\n:::\n\n'
        '::::: {.home-update-panel .home-resources}\n\n'
        '### 📚 Livros {#livros}\n\n'
        ':::: {.home-book}\n\n'
        '::: {.home-book-cover}\n'
        '![](images/livros/curso-de-calculo-volume-1.png)'
        '{fig-alt="Capa de Curso de Cálculo — Volume 1, de Celso Marcellini" width=112}\n'
        ':::\n\n'
        '::: {.home-book-copy}\n'
        '**Curso de Cálculo — Volume 1**\n\n'
        '*Fundamentos Matemáticos para o Estudo do Cálculo*\n\n'
        'São 17 capítulos, com exercícios comentados e códigos em Python para explorar os conceitos.\n\n'
        '[Leia o artigo de lançamento](posts/matematica/curso-de-calculo-volume-1.qmd) · '
        '[Veja o catálogo de livros](livros/index.qmd)\n'
        ':::\n\n'
        '::::\n\n'
        '### 🎓 Portal de Cursos {#portal-de-cursos}\n\n'
        'Explore nossos cursos de Matemática e Estatística, '
        'com aulas, exercícios, gráficos e quizzes interativos.\n\n'
        '[📘 Acessar o Portal de Cursos]'
        '(https://cursos.blogdomarcellini.com.br/)\n\n'
        ':::::\n\n'
        '::::::\n'
    )
    replacement = start + "\n" + panels + "\n" + end
    content = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: replacement, content, flags=re.S)
    index.write_text(content, encoding="utf-8")
    print(f"✅ Atualizados {len(articles)} artigos e o painel de Livros e Cursos")

if __name__ == "__main__":
    atualizar()
