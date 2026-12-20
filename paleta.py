#!/usr/bin/python3
"""Buscador local. Los ejemplos se copian como texto, nunca se ejecutan."""
import json
import sys
import unicodedata
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                   if not unicodedata.combining(c))


class Paleta(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="local.wangling.ComandosLATAM")
        filas = json.loads(Path(__file__).with_name("catalogo.json").read_text())
        self.indice = [(fila, normalizar(" ".join(fila))) for fila in filas]

    def do_activate(self):
        if not self.get_windows():
            self.construir()
        self.ventana.present()
        self.buscar.grab_focus()
        self.buscar.select_region(0, -1)

    def construir(self):
        self.ventana = Gtk.ApplicationWindow(application=self, title="DevPal LATAM · Paleta de comandos de software")
        self.ventana.set_icon_from_file(str(Path(__file__).with_name("arte") / "rias.svg"))
        estilo = Gtk.CssProvider()
        estilo.load_from_path(str(Path(__file__).with_name("sakura.css")))
        Gtk.StyleContext.add_provider_for_screen(self.ventana.get_screen(), estilo,
                                                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.ventana.set_default_size(940, 560)
        capas = Gtk.Overlay()
        self.ventana.add(capas)
        self.fondos = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                                transition_duration=1200)
        capas.add(self.fondos)
        for nombre in ("ocaso", "luna"):
            escena = Gtk.Box()
            escena.set_name(nombre)
            self.fondos.add_named(escena, nombre)
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=14)
        capas.add_overlay(caja)
        titulo = Gtk.Box(spacing=8)
        caja.pack_start(titulo, False, False, 0)
        cabecera = Gtk.Label(label="桜   DevPal LATAM   ·   Paleta de comandos de software", xalign=0)
        cabecera.set_name("sakura")
        titulo.pack_start(cabecera, True, True, 0)
        animar = Gtk.CheckButton(label="Animar fondo")
        titulo.pack_start(animar, False, False, 0)
        self.reloj = None
        animar.connect("toggled", lambda boton: self.animacion(boton.get_active()))
        animar.set_active(Gtk.Settings.get_default().get_property("gtk-enable-animations"))
        self.ventana.connect("destroy", lambda *_: self.animacion(False))
        barra = Gtk.Box(spacing=8)
        caja.pack_start(barra, False, False, 0)
        self.buscar = Gtk.SearchEntry(placeholder_text="Buscar por comando o tarea: rama, contenedor, tablet…")
        barra.pack_start(self.buscar, True, True, 0)
        self.grupo = Gtk.ComboBoxText()
        self.grupo.append_text("Todas")
        for grupo in sorted({fila[0] for fila, _ in self.indice}):
            self.grupo.append_text(grupo)
        self.grupo.set_active(0)
        barra.pack_start(self.grupo, False, False, 0)
        self.modelo = Gtk.ListStore(str, str, str)
        self.tabla = Gtk.TreeView(model=self.modelo, enable_search=False)
        self.tabla.set_activate_on_single_click(True)
        for i, titulo, ancho in ((0, "Herramienta", 125), (1, "Comando / ejemplo", 310), (2, "Para qué sirve", 360)):
            celda = Gtk.CellRendererText(xpad=5, ypad=4, ellipsize=Pango.EllipsizeMode.END)
            columna = Gtk.TreeViewColumn(titulo, celda, text=i)
            columna.set_sizing(Gtk.TreeViewColumnSizing.FIXED)
            columna.set_fixed_width(ancho)
            columna.set_resizable(True)
            columna.set_expand(i == 2)
            self.tabla.append_column(columna)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.tabla)
        caja.pack_start(scroll, True, True, 0)
        self.detalle = Gtk.Label(xalign=0, wrap=True, selectable=True)
        caja.pack_start(self.detalle, False, False, 0)
        edicion = Gtk.Box(spacing=8)
        self.ejemplo = Gtk.Entry(placeholder_text="Selecciona un comando para adaptarlo")
        edicion.pack_start(self.ejemplo, True, True, 0)
        self.boton = Gtk.Button(label="Copiar")
        edicion.pack_start(self.boton, False, False, 0)
        caja.pack_start(edicion, False, False, 0)
        self.estado = Gtk.Label(xalign=0)
        caja.pack_start(self.estado, False, False, 0)
        caja.pack_start(Gtk.Label(xalign=0, label="Clic o Enter: copiar · ↑ ↓: seleccionar · Puedes editar el ejemplo antes de pegarlo en tu terminal."), False, False, 0)
        self.buscar.connect("changed", self.filtrar)
        self.grupo.connect("changed", self.filtrar)
        self.tabla.get_selection().connect("changed", self.seleccionar)
        self.tabla.connect("row-activated", self.activar_fila)
        self.buscar.connect("activate", self.copiar)
        self.ejemplo.connect("activate", self.copiar)
        self.boton.connect("clicked", self.copiar)
        self.ventana.connect("key-press-event", self.tecla)
        self.filtrar()
        self.ventana.show_all()

    def animacion(self, activa):
        if self.reloj is not None:
            GLib.source_remove(self.reloj)
            self.reloj = None
        if activa:
            self.reloj = GLib.timeout_add_seconds(18, self.cambiar_fondo)

    def cambiar_fondo(self):
        actual = self.fondos.get_visible_child_name()
        self.fondos.set_visible_child_name("luna" if actual == "ocaso" else "ocaso")
        return GLib.SOURCE_CONTINUE

    def filtrar(self, *_):
        palabras = normalizar(self.buscar.get_text()).split()
        grupo = self.grupo.get_active_text()
        self.modelo.clear()
        for fila, texto in self.indice:
            if (grupo == "Todas" or fila[0] == grupo) and all(p in texto for p in palabras):
                self.modelo.append(fila)
        self.estado.set_text(f"{len(self.modelo)} coincidencias")
        self.boton.set_sensitive(bool(len(self.modelo)))
        if len(self.modelo):
            self.tabla.set_cursor(0)
            self.tabla.scroll_to_cell(0, None, True, 0, 0)
        else:
            self.ejemplo.set_text("")
            self.detalle.set_text("Sin resultados. Prueba otra palabra o elige «Todas».")

    def seleccionar(self, seleccion):
        modelo, it = seleccion.get_selected()
        if it is not None:
            self.ejemplo.set_text(modelo[it][1])
            self.detalle.set_text(modelo[it][2])

    def activar_fila(self, tabla, ruta, columna):
        tabla.set_cursor(ruta)
        self.copiar()

    def copiar(self, *_):
        texto = self.ejemplo.get_text().strip()
        if texto and len(self.modelo):
            portapapeles = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            portapapeles.set_text(texto, -1)
            portapapeles.store()
            self.estado.set_text("Copiado. Pega con Ctrl+Shift+V en la terminal o Ctrl+V en el editor.")

    def tecla(self, ventana, evento):
        if evento.keyval == Gdk.KEY_Escape:
            ventana.close()
            return True
        if self.buscar.is_focus() and evento.keyval in (Gdk.KEY_Up, Gdk.KEY_Down) and len(self.modelo):
            ruta, _ = self.tabla.get_cursor()
            pos = ruta.get_indices()[0] if ruta else 0
            delta = 1 if evento.keyval == Gdk.KEY_Down else -1
            self.tabla.set_cursor(max(0, min(pos + delta, len(self.modelo) - 1)))
            return True
        return False


if __name__ == "__main__":
    sys.exit(Paleta().run(sys.argv))
