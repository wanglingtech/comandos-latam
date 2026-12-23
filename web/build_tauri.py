"""Prepara los HTML autónomos que Tauri empaqueta."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESTINO = ROOT / "dist"


def preparar():
    DESTINO.mkdir(exist_ok=True)
    for nombre in ("index.html", "descargas.html"):
        origen = ROOT / nombre
        if not origen.is_file():
            raise FileNotFoundError(f"No se generó {nombre}.")
        shutil.copy2(origen, DESTINO / nombre)


if __name__ == "__main__":
    preparar()
