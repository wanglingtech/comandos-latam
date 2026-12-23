#!/usr/bin/python3
"""Comprueba actualizaciones y abre la paleta web autónoma."""
import shlex
import sys
import threading
import time
import webbrowser
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib, Gtk

from actualizador import comprobar_actualizacion


def id_aplicacion_instalado(raiz):
    lanzadores = Path(GLib.get_user_data_dir()) / "applications"
    ejecutable = (raiz / "paleta.py").resolve()
    for archivo in lanzadores.glob("*.desktop"):
        try:
            lineas = archivo.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        for linea in lineas:
            if not linea.startswith("Exec="):
                continue
            try:
                argumentos = shlex.split(linea.removeprefix("Exec="))
            except ValueError:
                continue
            if argumentos and Path(argumentos[0]).resolve() == ejecutable:
                return archivo.stem
    return "org.devpal.Latam"


class Paleta(Gtk.Application):
    def __init__(self):
        self.raiz = Path(__file__).resolve().parent
        super().__init__(application_id=id_aplicacion_instalado(self.raiz))
        self.cancelar = threading.Event()
        self.ventana = None
        self.pulso = None
        self.abrir_id = None
        self.cerrada = False

    def do_activate(self):
        if self.ventana is None:
            self.construir()
            threading.Thread(target=self.comprobar, daemon=True).start()
        self.ventana.present()

    def construir(self):
        arte = self.raiz / "arte"
        logos = sorted((arte / "logos").glob("*.png"))
        fondos = sorted((arte / "fondos").glob("*.jpg"))
        if not logos or not fondos:
            raise RuntimeError("Faltan logos o fondos en arte/")

        turno = int(time.time() // 18)
        logo = logos[turno % len(logos)]
        fondo = fondos[turno % len(fondos)]

        estilo = Gtk.CssProvider()
        estilo.load_from_path(str(self.raiz / "sakura.css"))

        self.ventana = Gtk.ApplicationWindow(
            application=self,
            title="DevPal LATAM · Actualización",
        )
        self.ventana.set_default_size(520, 390)
        self.ventana.set_resizable(False)
        self.ventana.set_position(Gtk.WindowPosition.CENTER)
        self.ventana.set_icon_from_file(str(logo))
        Gtk.StyleContext.add_provider_for_screen(
            self.ventana.get_screen(),
            estilo,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        fondo_css = Gtk.CssProvider()
        fondo_css.load_from_data(
            f"""#fondo-actualizador {{
                background-color: #141225;
                background-image: linear-gradient(rgba(11, 8, 19, .58), rgba(11, 8, 19, .78)),
                                  url("{fondo.as_uri()}");
                background-size: cover, cover;
                background-position: center, center;
            }}""".encode()
        )
        Gtk.StyleContext.add_provider_for_screen(
            self.ventana.get_screen(),
            fondo_css,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        self.proveedor_fondo = fondo_css

        overlay = Gtk.Overlay()
        self.ventana.add(overlay)
        fondo_widget = Gtk.Box()
        fondo_widget.set_name("fondo-actualizador")
        overlay.add(fondo_widget)

        tarjeta = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        tarjeta.set_name("actualizador")
        tarjeta.set_halign(Gtk.Align.CENTER)
        tarjeta.set_valign(Gtk.Align.CENTER)
        tarjeta.set_size_request(420, -1)
        overlay.add_overlay(tarjeta)

        imagen = Gtk.Image.new_from_pixbuf(
            GdkPixbuf.Pixbuf.new_from_file_at_scale(str(logo), 76, 76, True)
        )
        tarjeta.pack_start(imagen, False, False, 0)

        self.titulo = Gtk.Label(label="Preparando DevPal LATAM")
        self.titulo.set_name("actualizador-titulo")
        tarjeta.pack_start(self.titulo, False, False, 0)

        frase = Gtk.Label(label="Cada comando puede abrir un nuevo camino.")
        frase.set_name("actualizador-frase")
        tarjeta.pack_start(frase, False, False, 0)

        self.estado = Gtk.Label(
            label="Buscando una actualización segura antes de abrir la paleta."
        )
        self.estado.set_name("actualizador-estado")
        self.estado.set_line_wrap(True)
        tarjeta.pack_start(self.estado, False, False, 0)

        self.progreso = Gtk.ProgressBar()
        self.progreso.set_show_text(True)
        self.progreso.set_text("Comprobando…")
        tarjeta.pack_start(self.progreso, False, False, 4)

        self.boton = Gtk.Button(label="Abrir DevPal")
        self.boton.set_sensitive(False)
        self.boton.connect("clicked", self.abrir_pagina)
        tarjeta.pack_start(self.boton, False, False, 0)

        self.ventana.connect("delete-event", self.al_cerrar)
        self.ventana.show_all()
        self.pulso = GLib.timeout_add(100, self.animar_progreso)

    def animar_progreso(self):
        if self.cerrada:
            self.pulso = None
            return GLib.SOURCE_REMOVE
        self.progreso.pulse()
        return GLib.SOURCE_CONTINUE

    def comprobar(self):
        def informar(mensaje):
            if not self.cancelar.is_set():
                GLib.idle_add(self.mostrar_estado, mensaje)

        estado, mensaje = comprobar_actualizacion(
            self.raiz,
            informar=informar,
            cancelar=self.cancelar,
        )
        GLib.idle_add(self.finalizar_comprobacion, estado, mensaje)

    def mostrar_estado(self, mensaje):
        if self.cerrada:
            return GLib.SOURCE_REMOVE
        self.titulo.set_text("Actualizando DevPal LATAM")
        self.estado.set_text(mensaje)
        self.progreso.set_text("Buscando cambios…")
        return GLib.SOURCE_REMOVE

    def finalizar_comprobacion(self, resultado, mensaje):
        if self.cerrada:
            return GLib.SOURCE_REMOVE
        if self.pulso is not None:
            GLib.source_remove(self.pulso)
            self.pulso = None

        if resultado == "actualizada-ahora":
            self.titulo.set_text("¡Actualización lista!")
            self.progreso.set_text("Actualizado")
        elif resultado == "actualizada":
            self.titulo.set_text("Ya tienes la última versión")
            self.progreso.set_text("Al día")
        else:
            self.titulo.set_text("Abriendo la versión disponible")
            self.progreso.set_text("Sin cambios aplicados")

        self.estado.set_text(mensaje)
        self.progreso.set_fraction(1)
        self.boton.set_sensitive(True)
        self.abrir_id = GLib.timeout_add(1800, self.abrir_pagina)
        return GLib.SOURCE_REMOVE

    def abrir_pagina(self, *_):
        self.abrir_id = None
        self.boton.set_sensitive(False)
        pagina = self.raiz / "index.html"
        if not pagina.is_file():
            self.estado.set_text("No se encontró index.html en la carpeta de la aplicación.")
            return GLib.SOURCE_REMOVE
        try:
            abierta = webbrowser.open(pagina.as_uri(), new=1)
        except (webbrowser.Error, OSError) as error:
            self.estado.set_text(f"No se pudo abrir el navegador: {error}")
            self.boton.set_sensitive(True)
            return GLib.SOURCE_REMOVE
        if not abierta:
            self.estado.set_text("No se pudo abrir el navegador; intenta de nuevo o abre index.html.")
            self.boton.set_sensitive(True)
            return GLib.SOURCE_REMOVE

        self.cancelar.set()
        self.cerrada = True
        self.ventana.destroy()
        self.quit()
        return GLib.SOURCE_REMOVE

    def al_cerrar(self, *_):
        self.cancelar.set()
        self.cerrada = True
        if self.pulso is not None:
            GLib.source_remove(self.pulso)
            self.pulso = None
        if self.abrir_id is not None:
            GLib.source_remove(self.abrir_id)
            self.abrir_id = None
        return False


if __name__ == "__main__":
    sys.exit(Paleta().run(sys.argv))
