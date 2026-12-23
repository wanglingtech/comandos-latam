"""Empaqueta la paleta portable sin dependencias ni llamadas de red."""
import base64
import json
import re
from pathlib import Path

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent


def generar():
    filas = json.loads((ROOT / "catalogo.json").read_text(encoding="utf-8"))
    datos = json.dumps(filas, ensure_ascii=False).replace("<", "\\u003c")
    plantilla = (WEB / "plantilla.html").read_text(encoding="utf-8")

    def imagenes(carpeta):
        formatos = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }
        imagenes_por_nombre = {}
        if not carpeta.is_dir():
            return imagenes_por_nombre
        for archivo in sorted(carpeta.iterdir()):
            mime = formatos.get(archivo.suffix.lower())
            if not archivo.is_file() or mime is None:
                continue
            if archivo.stem in imagenes_por_nombre:
                raise ValueError(f"Hay más de una imagen con el nombre {archivo.stem} en {carpeta}.")
            contenido = base64.b64encode(archivo.read_bytes()).decode("ascii")
            imagenes_por_nombre[archivo.stem] = f"data:{mime};base64,{contenido}"
        return imagenes_por_nombre

    fondos_dir = ROOT / "arte" / "fondos"
    fondos = {
        resolucion: imagenes(fondos_dir / resolucion)
        for resolucion in ("mobile", "tablet", "desktop")
    }
    fondos["default"] = imagenes(fondos_dir)
    if not any(fondos.values()):
        raise ValueError("Faltan fondos compatibles en arte/fondos/")

    arte = {
        "logos": list(imagenes(ROOT / "arte" / "logos").values()),
        "fondos": fondos,
    }
    if not arte["logos"]:
        raise ValueError("Faltan logos compatibles en arte/logos/.")

    version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version):
        raise ValueError(f"La versión {version!r} no cumple SemVer.")
    manifiesto_rust = (ROOT / "src-tauri" / "Cargo.toml").read_text(encoding="utf-8")
    paquete_rust = re.search(r"(?ms)^\[package\]\s*(.*?)(?=^\[|\Z)", manifiesto_rust)
    version_rust = (
        re.search(r'(?m)^version\s*=\s*"([^"]+)"', paquete_rust.group(1))
        if paquete_rust
        else None
    )
    if not version_rust or version_rust.group(1) != version:
        raise ValueError("Sincroniza la versión de package.json y src-tauri/Cargo.toml.")

    replacements = {
        "__CATALOGO__": datos,
        "__ARTE__": json.dumps(arte),
        "__ESTILOS__": (WEB / "estilos.css").read_text(encoding="utf-8"),
        "__APP_JS__": (WEB / "app.js").read_text(encoding="utf-8"),
    }
    for marker, value in replacements.items():
        if plantilla.count(marker) != 1:
            raise ValueError(f"La plantilla requiere exactamente un marcador {marker}.")
        plantilla = plantilla.replace(marker, value)
    if "__VERSION__" not in plantilla:
        raise ValueError("La plantilla requiere el marcador __VERSION__.")
    plantilla = plantilla.replace("__VERSION__", version)
    (ROOT / "index.html").write_text(plantilla, encoding="utf-8")

    descargas = (WEB / "descargas.html").read_text(encoding="utf-8")
    if "__VERSION__" not in descargas:
        raise ValueError("La página de descargas requiere el marcador __VERSION__.")
    (ROOT / "descargas.html").write_text(
        descargas.replace("__VERSION__", version),
        encoding="utf-8",
    )


if __name__ == "__main__":
    generar()
