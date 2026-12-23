Los ejemplos de `catalogo.json` combinan recetas locales con páginas en español
de [tldr-pages](https://github.com/tldr-pages/tldr), © equipo y colaboradores
de tldr-pages, bajo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Se adaptaron las descripciones y se sustituyó la notación de alternativas de
tldr por un ejemplo editable. No todos los programas del catálogo están instalados.

El listado de Git proviene de `git help -a` y `git --list-cmds=main,builtins`;
las traducciones de Git 2.53 proceden de [git/git, po/es.po](https://github.com/git/git/blob/v2.53.0/po/es.po)
(GPL-2.0). Los comandos internos también se incluyen como referencia.

Las páginas de tldr se agrupan por herramienta en `generar_catalogo.py`.
Además de las categorías anteriores, se incluyen páginas de AWS CLI, Google
Cloud CLI, Terraform, Ansible, SQLite, MySQL/MariaDB, Redis y Helm; Podman se
agrupa con Docker. También se agrupan páginas de Aider, llm, curl, nc, mtr y
herramientas de frameworks modernos. Las recetas revisadas manualmente se
mantienen en `recetas/*.tsv` y complementan esas páginas con tareas habituales
y avisos cuando una operación puede modificar recursos o datos.

Las recetas recientes incluyen la CLI actual de GitHub Copilot y su integración
en vista previa con `gh`, según la [documentación de Copilot CLI](https://docs.github.com/copilot/concepts/agents/about-copilot-cli)
y el [manual `gh copilot`](https://cli.github.com/manual/gh_copilot). No se
recomienda instalar la antigua extensión `github/gh-copilot`, archivada y
deprecada en 2025. Otras referencias oficiales: [Gemini CLI](https://github.com/google-gemini/gemini-cli),
[Claude Code](https://code.claude.com/docs/en/cli-reference), [Ollama CLI](https://docs.ollama.com/cli),
[Expo CLI](https://docs.expo.dev/more/expo-cli/), [Drizzle Kit](https://orm.drizzle.team/docs/kit-overview),
[Vitest](https://vitest.dev/guide/cli) y [Playwright](https://playwright.dev/docs/test-cli).

Para ampliar el catálogo, añade a `recetas.tsv` una línea con categoría,
comando y descripción separados por tabuladores. Regenera desde esta carpeta:

```sh
curl -fL https://github.com/tldr-pages/tldr/releases/latest/download/tldr-pages.es.zip -o /tmp/tldr-pages.es.zip
curl -fL https://raw.githubusercontent.com/git/git/v2.53.0/po/es.po -o /tmp/git-es.po
python3 generar_catalogo.py /tmp/tldr-pages.es.zip /tmp/git-es.po
```
