"""Gera os recursos estáticos a partir do manifesto de migração."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

BLOG = "https://blogdomarcellini.com.br"
PORTAL = "cursos.blogdomarcellini.com.br"
MANIFESTO = Path(__file__).with_name("redirecionamentos-legados.json")
CAMINHO_ANTIGO = re.compile(r"posts/cursos/(?:[A-Za-z0-9._-]+/)+[A-Za-z0-9._-]+\.html")


def carregar_manifesto(arquivo=MANIFESTO):
    entradas = json.loads(arquivo.read_text(encoding="utf-8"))
    if not isinstance(entradas, list) or not entradas:
        raise ValueError("O manifesto de redirecionamentos deve conter uma lista de entradas.")

    origens = set()
    for entrada in entradas:
        if not isinstance(entrada, dict):
            raise ValueError("Entrada inválida no manifesto de redirecionamentos.")
        origem = entrada.get("caminho_antigo")
        if (not isinstance(origem, str) or not CAMINHO_ANTIGO.fullmatch(origem)
                or any(p in (".", "..") for p in origem.split("/"))):
            raise ValueError(f"Caminho antigo inválido: {origem}")
        if origem in origens:
            raise ValueError(f"Origem duplicada: {origem}")
        origens.add(origem)
        if entrada.get("url_antiga") != f"{BLOG}/{origem}":
            raise ValueError(f"URL antiga incorreta: {origem}")
        destino = entrada.get("destino")
        if not isinstance(destino, str):
            raise ValueError(f"Destino inválido: {origem}")
        url = urlsplit(destino)
        if (url.scheme != "https" or url.netloc != PORTAL
                or not url.path.startswith("/posts/cursos/")
                or url.path.endswith(".html") or url.query or url.fragment
                or any(p in (".", "..") for p in url.path.split("/"))):
            raise ValueError(f"Destino deve apontar diretamente para o Portal de Cursos: {origem}")
        titulo = entrada.get("titulo")
        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError(f"Título ausente: {origem}")
    return entradas


def html_redirecionamento(entrada):
    titulo = escape(entrada["titulo"])
    destino = escape(entrada["destino"], quote=True)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{titulo} | Portal de Cursos</title>
  <link rel="canonical" href="{destino}">
  <meta http-equiv="refresh" content="0; url={destino}">
</head>
<body>
  <main>
    <h1>{titulo}</h1>
    <p>Esta aula foi transferida para o Portal de Cursos do Marcellini.</p>
    <p><a href="{destino}">Acesse a aula {titulo} no Portal de Cursos</a>.</p>
  </main>
</body>
</html>
"""


def gerar(raiz, entradas):
    for entrada in entradas:
        arquivo = raiz / entrada["caminho_antigo"]
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(html_redirecionamento(entrada), encoding="utf-8")


if __name__ == "__main__":
    gerar(Path(__file__).resolve().parent, carregar_manifesto())
