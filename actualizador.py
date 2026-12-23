"""Actualiza el checkout desde origin/main sin sobrescribir cambios locales."""
import os
import subprocess
from pathlib import Path


def _git(raiz, *argumentos, timeout=45):
    entorno = os.environ.copy()
    entorno["GIT_TERMINAL_PROMPT"] = "0"
    entorno["GCM_INTERACTIVE"] = "never"
    return subprocess.run(
        ["git", "-C", str(raiz), *argumentos],
        capture_output=True,
        check=False,
        env=entorno,
        text=True,
        timeout=timeout,
    )


def comprobar_actualizacion(raiz, informar=lambda _mensaje: None, cancelar=None):
    raiz = Path(raiz).resolve()

    def cancelado():
        return cancelar is not None and cancelar.is_set()

    try:
        repo = _git(raiz, "rev-parse", "--show-toplevel")
        if repo.returncode:
            return "sin-git", "Esta copia no es un clon Git; se abrirá la versión local."
        if Path(repo.stdout.strip()).resolve() != raiz:
            return "sin-git", "El lanzador no está en la raíz del repositorio."

        rama = _git(raiz, "branch", "--show-current")
        if rama.returncode or rama.stdout.strip() != "main":
            return "otra-rama", "La actualización automática solo se aplica desde main."

        remoto = _git(raiz, "remote", "get-url", "origin")
        if remoto.returncode:
            return "sin-remoto", "No hay un remoto origin configurado; se abrirá la copia local."

        cambios = _git(raiz, "status", "--porcelain")
        if cambios.returncode:
            return "error", "Git no pudo revisar el estado local; se abrirá la copia disponible."
        if cambios.stdout.strip():
            return "cambios-locales", "Hay cambios locales; no se modificó ningún archivo."
        if cancelado():
            return "cancelada", "Comprobación cancelada."

        informar("Buscando actualizaciones en origin/main…")
        descarga = _git(
            raiz,
            "fetch",
            "--quiet",
            "origin",
            "+refs/heads/main:refs/remotes/origin/main",
        )
        if descarga.returncode:
            return "sin-conexion", "No se pudo consultar origin/main; se abrirá la versión local."
        if cancelado():
            return "cancelada", "Comprobación cancelada."

        actual = _git(raiz, "rev-parse", "HEAD")
        disponible = _git(raiz, "rev-parse", "refs/remotes/origin/main")
        if actual.returncode or disponible.returncode:
            return "error", "No se pudo identificar la versión local o remota."
        if actual.stdout.strip() == disponible.stdout.strip():
            return "actualizada", "Ya tienes la última versión."

        avance = _git(raiz, "merge-base", "--is-ancestor", "HEAD", "origin/main")
        if avance.returncode:
            remoto_atrasado = _git(
                raiz, "merge-base", "--is-ancestor", "origin/main", "HEAD"
            )
            if remoto_atrasado.returncode == 0:
                return "local-mas-nueva", "La copia local tiene commits posteriores al remoto."
            return "divergida", "Las ramas local y remota divergen; no se aplicaron cambios."

        cambios = _git(raiz, "status", "--porcelain")
        if cambios.returncode or cambios.stdout.strip():
            return "cambios-locales", "Aparecieron cambios locales; se conservó la copia sin modificar."
        if cancelado():
            return "cancelada", "Comprobación cancelada."

        informar("Aplicando la actualización de forma segura…")
        fusion = _git(raiz, "merge", "--ff-only", "origin/main")
        if fusion.returncode:
            return "error", "Git no pudo aplicar el avance; se conservaron los archivos locales."
        return "actualizada-ahora", "Actualización instalada correctamente."
    except subprocess.TimeoutExpired:
        return "tiempo-agotado", "La comprobación tardó demasiado; se abrirá la versión local."
    except OSError:
        return "sin-git", "No se pudo ejecutar Git; se abrirá la versión local."
