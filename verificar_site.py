"""Confere os arquivos gerados antes da publicação."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import re

from gerar_redirecionamentos import carregar_manifesto, html_redirecionamento


class Redirecionamento(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refresh = []
        self.canonicos = []
        self.links = set()
        self.link_atual = None
        self.no_corpo = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "body":
            self.no_corpo = True
        elif tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.refresh.append(attrs.get("content") or "")
        elif tag == "link" and "canonical" in (attrs.get("rel") or "").lower().split():
            self.canonicos.append(attrs.get("href"))
        elif tag == "a" and self.no_corpo:
            if "hidden" not in attrs and attrs.get("aria-hidden") != "true":
                self.link_atual = attrs.get("href")

    def handle_data(self, data):
        if self.link_atual and data.strip():
            self.links.add(self.link_atual)

    def handle_endtag(self, tag):
        if tag in ("a", "body"):
            self.link_atual = None
        if tag == "body":
            self.no_corpo = False


def verificar_redirecionamentos(root):
    erros = []
    try:
        entradas = carregar_manifesto()
    except (OSError, ValueError) as erro:
        return [f"Manifesto de redirecionamentos inválido: {erro}"]
    previstos = {Path(entrada["caminho_antigo"]) for entrada in entradas}
    encontrados = {
        p.relative_to(root) for p in (root / "posts/cursos").rglob("*.html")
    }
    for caminho in sorted(encontrados - previstos):
        erros.append(f"{caminho}: HTML legado sem origem no manifesto")
    for entrada in entradas:
        caminho = Path(entrada["caminho_antigo"])
        destino = entrada["destino"]
        arquivo = root / caminho
        if not arquivo.is_file():
            erros.append(f"{caminho}: arquivo de redirecionamento ausente")
            continue
        pagina = Redirecionamento()
        try:
            html = arquivo.read_text(encoding="utf-8")
            pagina.feed(html)
        except UnicodeDecodeError:
            erros.append(f"{caminho}: o HTML deve estar em UTF-8")
            continue
        pagina.close()
        quantidade_anterior = len(erros)
        imediato = rf"\s*0\s*;\s*(?i:url)\s*=\s*{re.escape(destino)}\s*"
        if len(pagina.refresh) != 1 or not re.fullmatch(imediato, pagina.refresh[0]):
            erros.append(f"{caminho}: meta refresh imediato deve apontar para {destino}")
        if pagina.canonicos != [destino]:
            erros.append(f"{caminho}: URL canônica deve apontar para {destino}")
        if destino not in pagina.links:
            erros.append(f"{caminho}: link alternativo com texto deve apontar para {destino}")
    return erros


class Referencias(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and (key == "src" or (key == "href" and tag in ("a", "link"))):
                self.links.append(value)

def verificar():
    root = Path("docs").resolve()
    errors = []
    source = Path("posts.json").read_bytes()
    if source != (root / "posts.json").read_bytes():
        errors.append("O índice publicado difere do índice canônico")
    for post in json.loads(source):
        if not (root / post["href"]).is_file():
            errors.append(f"Post não renderizado: {post['href']}")
    pages = list(root.rglob("*.html"))
    for page in pages:
        parser = Referencias()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        for link in parser.links:
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            target = root / path.lstrip("/") if path.startswith("/") else page.parent / path
            if not target.exists():
                errors.append(f"{page.relative_to(root)}: destino ausente {link}")
    errors.extend(verificar_redirecionamentos(root))
    if errors:
        print("\n".join(sorted(set(errors))))
        return 1
    print(f"✅ {len(pages)} páginas verificadas; posts, recursos e redirecionamentos íntegros")
    return 0

if __name__ == "__main__":
    raise SystemExit(verificar())
