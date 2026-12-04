# Blog do Marcellini

[![XERJ Corpus Hub contributor](https://hub.xerj.org/contributors/marcellini-celso/badge.svg)](https://hub.xerj.org/contributors/marcellini-celso)

Blog pessoal de Celso Marcellini sobre Matemática, Estatística, Física e Programação, com explicações didáticas, exemplos em R/Python e tipografia matemática.

O Blog do Marcellini contribui com o XERJ Corpus Hub desde 19 de novembro de 2026. A versão de referência do repositório está disponível sob licença MIT, com atribuição. [Consulte o corpus do Blog](https://hub.xerj.org/corpus/marcellini-celso--blog-marcellini-pt).

🌐 **[Acesse o Blog do Marcellini](https://blogdomarcellini.com.br/)**

## Conteúdo

- [Curso de Cálculo Diferencial e Integral](https://blogdomarcellini.com.br/posts/cursos/matematica/calculo/index.html): Módulo 1 com 17 aulas principais e 6 aprofundamentos; demais módulos em construção.
- [Curso sobre a Distribuição Normal](https://blogdomarcellini.com.br/posts/cursos/estatistica/distribuicao_normal/index.html).
- [Física, História e Epistemologia](https://blogdomarcellini.com.br/posts/fisica/historia-epistemologia/index.html).
- [Inteligência Artificial](https://blogdomarcellini.com.br/posts/programacao/ia/index.html).
- [Modelos e templates de Quarto](https://blogdomarcellini.com.br/posts/programacao/quarto/modelos-hub.html).

## Ferramentas

O site usa Quarto e GitHub Pages, com saída em `docs/`, tema `cosmo` e estilos em `styles.css` e `assets/css/`. A publicação no Pages acompanha a branch `main`.

O ambiente precisa de Quarto, Python 3, PyYAML, matplotlib e wordcloud. Os exemplos executáveis também usam R/Python e os respectivos pacotes; mantenha as dependências dos artigos instaladas no ambiente de renderização.

## Atualizar e conferir

O ambiente habitual está em /home/celso/.env. Na raiz do projeto:

```bash
source ./ambiente-blog.sh
```

O auxiliar usa o ambiente ativo ou $HOME/.env, com .venv local como alternativa. Para selecionar outro ambiente, defina BLOG_PYTHON_ENV. Em outra máquina, crie um ambiente virtual e instale requirements.txt.

Depois, atualize e confira:

```bash
bash atualizar_tudo.sh
python3 -m unittest discover -s tests -v
quarto render
python3 verificar_site.py
quarto preview
```

`atualizar_tudo.sh` atualiza separadamente os seis artigos e as seis aulas mais recentes da página inicial, gera o índice, atualiza tags e valida a integridade. Os metadados vêm do front matter YAML dos arquivos `.qmd`; use datas ISO (`AAAA-MM-DD`) e `draft: true` para textos que não devem entrar nos índices. Arquivos novos entram na seleção sem precisar de um commit prévio.

`posts.json` na raiz é o índice canônico gerado por `gerar_posts_json.py`; Quarto o copia para `docs/posts.json` como recurso. Os geradores de tags leem a versão da raiz. Não edite o JSON manualmente. Empates de data são resolvidos pelo caminho em ordem natural decrescente (por exemplo, 1.10 aparece antes de 1.9 na lista de novidades). As listas exibem datas de publicação; uma renderização não altera essas datas.

### Endereços antigos de Cálculo

O manifesto `redirecionamentos-legados.json` reúne as origens, os destinos e as evidências da conferência da migração. Atualize o manifesto para alterar um redirecionamento. Antes de cada renderização, o Quarto chama `python3 gerar_redirecionamentos.py` para gerar os HTMLs intermediários nos caminhos antigos em `posts/cursos/`. A seção `resources` copia esses arquivos para os mesmos caminhos relativos em `docs/`, que é a pasta publicada. Os intermediários são ignorados pelo Git, e os HTMLs distribuídos em `docs/` são versionados. Os redirecionamentos estáticos ficam fora das listagens, da busca e do sitemap.

`python3 verificar_site.py` compara os HTMLs publicados localmente com o manifesto. O teste verifica meta refresh imediato, URL canônica, link alternativo e correspondência com o HTML esperado. O manifesto exige origens únicas no Blog e destinos HTTPS diretos no domínio do Portal, o que impede ciclos entre as rotas gerenciadas.

As observações HTTP do manifesto registram a conferência da migração. Para verificá-las novamente, faça consultas HTTPS separadas, por exemplo com `curl -fLsS -o /dev/null -w '%{http_code}\n' URL_DO_DESTINO`. A geração e os testes locais usam somente os arquivos do projeto.


## Publicar

Confira as diferenças e os arquivos novos antes de publicar:

```bash
git status --short
git diff
bash publicar-blog.sh "Atualiza o blog e o Módulo 1 de Cálculo"
```

O script exige `main`, verifica se o remoto avançou, atualiza os índices, renderiza o site, confere o JSON gerado e registra as alterações antes do push. Ele interrompe a publicação quando uma etapa falha. Arquivos já preparados para commit devem ser revisados e tratados antes de executar o script. Novos arquivos fora dos padrões previstos devem ser adicionados explicitamente ao fluxo.

Após o push, acompanhe a execução em [GitHub Actions](https://github.com/marcellini-celso/blog-marcellini-pt/actions) e confira o blog publicado.

## Contato

[prof.marcellini@gmail.com](mailto:prof.marcellini@gmail.com)
