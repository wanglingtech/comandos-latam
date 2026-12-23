"""Genera catalogo.json sin ejecutar los ejemplos. Argumentos: zip tldr español, po de Git."""
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CATEGORIES = {
    "Git": "git gitk scalar",
    "Flutter": "flutter", "Dart": "dart", "Docker": "docker podman",
    "GitHub CLI": "gh", "GitHub Copilot": "copilot",
    "IA / LLM CLI": "aider claude gemini llm",
    "Android / ADB": "adb",
    "Kubernetes": "kubectl helm",
    "AWS CLI": "aws", "Google Cloud CLI": "gcloud", "Terraform": "terraform",
    "Ansible": "ansible",
    "SQLite": "sqlite3", "MySQL / MariaDB": "mysql mysqldump mariadb",
    "Redis": "redis",
    "Python": "python python3 pip pip3 pipenv uv pytest pyenv ruff",
    "Node.js / TypeScript": "node yarn bun deno tsc",
    "Paquetes · npm": "npm", "Paquetes · pnpm": "pnpm", "Paquetes · npx": "npx",
    "Ruby on Rails": "rails", "Vite": "vite",
    "Rust": "cargo rustup rustc", "Go": "go gofmt",
    "Astro": "astro", "Svelte": "svelte sv", "Solid": "solid",
    "Expo": "expo", "Tauri": "tauri", "Drizzle": "drizzle drizzle-kit",
    "Vitest": "vitest", "Playwright": "playwright",
    "C / C++": "cc gcc g++ clang cmake make ninja",
    "Java / Kotlin": "java javac gradle mvn kotlin kotlinc",
    "PHP": "php composer artisan", "Ruby": "ruby gem bundle rake",
    "C# / .NET": "dotnet", "Swift": "swift", "Lua": "lua",
    "PostgreSQL": "psql pg_dump pg_restore createdb pg_isready",
    "Godot": "godot", "Ollama": "ollama",
    "Red · diagnóstico": "curl ss dig nc mtr tcpdump",
    "Bash / Linux": "bash zsh pwd cd ls cat head tail cp mv mkdir touch find grep rg sed awk sort uniq cut tr wc printf echo test read chmod stat date du df tar gzip xargs tee env export alias history jobs ps top free man less diff which type dirname basename realpath readlink seq sleep file jq systemctl journalctl flatpak apt apt-cache uname lsblk df tree",
}


def translations(path):
    result = {}
    for block in Path(path).read_text().split("\n\n"):
        if "#, fuzzy" in block:
            continue
        fields = {}
        key = None
        for line in block.splitlines():
            if line.startswith(("msgid ", "msgstr ")):
                key, raw = line.split(" ", 1)
                fields[key] = ast.literal_eval(raw)
            elif line.startswith('"') and key:
                fields[key] += ast.literal_eval(line)
        if fields.get("msgstr"):
            result[fields.get("msgid")] = fields["msgstr"]
    return result


def example(match):
    value = match[1]
    if value.startswith("[") and value.endswith("]"):
        return value[1:-1].split("|")[0]
    return value.split("|")[0]


def build(zipfile, po):
    entries = {}

    def add(group, command, description):
        entries.setdefault((group, command), description)

    for file in [ROOT / "recetas.tsv", *sorted((ROOT / "recetas").glob("*.tsv"))]:
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            fields = line.split("\t")
            if len(fields) != 3 or not all(field.strip() for field in fields):
                raise ValueError(f"{file.name}:{number}: se esperan tres campos TSV")
            add(*fields)

    groups = {name: group for group, names in CATEGORIES.items() for name in names.split()}
    with ZipFile(zipfile) as pages:
        for path in sorted(pages.namelist()):
            if not path.startswith(("common/", "linux/")) or not path.endswith(".md"):
                continue
            group = groups.get(Path(path).stem.split("-")[0])
            if not group:
                continue
            description = ""
            for line in pages.read(path).decode().splitlines():
                if line.startswith("- "):
                    description = line[2:].rstrip(":").replace("`", "")
                elif description and line.startswith("`") and line.endswith("`"):
                    command = re.sub(r"\{\{(.*?)\}\}", example, line[1:-1])
                    if not command.startswith("tldr "):
                        add(group, command, description)
                    description = ""

    localized = translations(po)
    localized.update({
        "Download missing objects in a partial clone": "Descargar objetos que faltan en un clon parcial.",
        "Show logs with differences each commit introduces": "Ver el historial con las diferencias de cada commit.",
        "Compute object ID and optionally create an object from a file": "Calcular el identificador de un objeto y, opcionalmente, guardarlo.",
    })
    listing = subprocess.check_output(
        ["git", "help", "-a", "--no-aliases", "--no-external-commands"],
        env={**os.environ, "LC_ALL": "C"}, text=True)
    for line in listing.splitlines():
        if line.startswith("User-facing repository"):
            break
        match = re.fullmatch(r"   (\S+)\s+(.+)", line)
        if match:
            name, text = match.groups()
            command = name if name in {"gitk", "scalar"} else "git " + name
            add("Git", command, localized.get(text, text))
    internal = {
        "checkout--worker": "Trabajador interno del checkout paralelo.",
        "credential-cache--daemon": "Proceso interno de la caché temporal de credenciales.",
        "difftool--helper": "Ayudante interno que abre el comparador de archivos.",
        "fsck-objects": "Alias de git fsck: verificar la integridad del repositorio.",
        "fsmonitor--daemon": "Servicio de Git que observa cambios del sistema de archivos.",
        "http-fetch": "Obtener objetos de otro repositorio mediante HTTP.",
        "http-push": "Enviar objetos a un servidor HTTP compatible con WebDAV.",
        "init-db": "Alias histórico de git init: inicializar un repositorio.",
        "pickaxe": "Alias histórico de git blame: ver el origen de cada línea.",
        "receive-pack": "Lado servidor de una operación push.",
        "sh-i18n--envsubst": "Sustituir variables en mensajes traducidos de los scripts de Git.",
        "shell": "Shell restringida para servidores de repositorios.",
        "stage": "Alias de git add: preparar cambios.",
        "submodule--helper": "Ayudante interno de git submodule.",
        "subtree": "Integrar otro proyecto en una subcarpeta y sincronizar sus cambios.",
        "upload-archive": "Atender peticiones remotas de git archive.",
        "upload-archive--writer": "Trabajador interno que escribe el archivo solicitado.",
        "upload-pack": "Lado servidor de las operaciones fetch y clone.",
        "web--browse": "Abrir una dirección en el navegador configurado para Git.",
    }
    for name in subprocess.check_output(["git", "--list-cmds=main,builtins"], text=True).split():
        if name in {"gitk", "scalar"}:
            continue
        desc = internal.get(name)
        if name.startswith("remote-"):
            desc = f"Adaptador de transporte de Git: {name.removeprefix('remote-')}."
        if name.startswith("merge-"):
            desc = f"Ayudante de fusión de Git: {name.removeprefix('merge-')}."
        add("Git", "git " + name, desc or "Subcomando de Git; consulta git help " + name + ".")
    rows = [[group, cmd, desc] for (group, cmd), desc in entries.items()]
    (ROOT / "catalogo.json").write_text(json.dumps(rows, ensure_ascii=False))
    print(f"{len(rows)} ejemplos y comandos, {len(set(row[0] for row in rows))} categorías")


if __name__ == "__main__":
    build(*sys.argv[1:])
