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
agrupa con Docker. Las recetas revisadas manualmente se mantienen en
`recetas/*.tsv` y complementan esas páginas con tareas habituales y avisos
cuando una operación puede modificar recursos o datos.

Para ampliar el catálogo, añade a `recetas.tsv` una línea con categoría,
comando y descripción separados por tabuladores. Regenera desde esta carpeta:

```sh
curl -fL https://github.com/tldr-pages/tldr/releases/latest/download/tldr-pages.es.zip -o /tmp/tldr-pages.es.zip
curl -fL https://raw.githubusercontent.com/git/git/v2.53.0/po/es.po -o /tmp/git-es.po
python3 generar_catalogo.py /tmp/tldr-pages.es.zip /tmp/git-es.po
```
