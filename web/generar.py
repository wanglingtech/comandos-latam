"""Empaqueta la paleta portable sin dependencias ni llamadas de red."""
import base64
import json
from pathlib import Path

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent


def generar():
    filas = json.loads((ROOT / "catalogo.json").read_text(encoding="utf-8"))
    datos = json.dumps(filas, ensure_ascii=False).replace("<", "\\u003c")
    plantilla = (WEB / "plantilla.html").read_text(encoding="utf-8")
    def imagenes(carpeta, extension, mime):
        return ["data:" + mime + ";base64," + base64.b64encode(p.read_bytes()).decode("ascii")
                for p in sorted((ROOT / "arte" / carpeta).glob("*." + extension))]
    arte = {"logos": imagenes("logos", "png", "image/png"),
            "fondos": imagenes("fondos", "jpg", "image/jpeg")}
    if not all(arte.values()):
        raise ValueError("Faltan logos o fondos en arte/")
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
    (ROOT / "index.html").write_text(plantilla, encoding="utf-8")


if __name__ == "__main__":
    generar()
