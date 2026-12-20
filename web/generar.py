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
    if plantilla.count("__CATALOGO__") != 1:
        raise ValueError("La plantilla requiere un marcador de catálogo.")
    icono = base64.b64encode((ROOT / "arte/rias.svg").read_bytes()).decode("ascii")
    html = plantilla.replace("__RIAS__", "data:image/svg+xml;base64," + icono)
    (ROOT / "index.html").write_text(html.replace("__CATALOGO__", datos), encoding="utf-8")


if __name__ == "__main__":
    generar()
