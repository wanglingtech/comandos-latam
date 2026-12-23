# Arquitectura y funcionamiento

DevPal LATAM tiene un catálogo y una interfaz web offline que pueden abrirse solos o empaquetarse dentro de Tauri. Tauri añade un host nativo en Rust para funciones que un HTML abierto en el navegador no puede realizar, como consultar el updater integrado o reiniciar la aplicación después de instalar una actualización.

## 1. Catálogo y frontend

```text
recetas.tsv + recetas/*.tsv + catálogo preparado
                  │
                  ▼
             catalogo.json
                  │
web/plantilla.html + web/estilos.css + web/app.js + arte/
                  │  python3 web/generar.py
                  ▼
          index.html + descargas.html
```

- Las recetas se mantienen en TSV y el catálogo procesado vive en `catalogo.json`.
- `web/generar.py` inserta catálogo, estilos, lógica y arte local en la plantilla, valida la versión y genera los dos HTML.
- `index.html` es el producto web autónomo; la interfaz funciona offline una vez descargado.
- `web/app.js` gestiona búsqueda, filtros, selección/copiar, favoritos, ajustes y comprobación de versiones. El almacenamiento de preferencias es local al navegador.
- `web/descargas.html` consulta GitHub Releases para detectar instaladores disponibles. Para resolver la última versión necesita conexión a GitHub.
- `web/build_tauri.py` copia `index.html` y `descargas.html` a `dist/`; `dist/` es salida generada, no fuente.

El generador incorpora imágenes locales como datos embebidos para que el HTML no necesite descargarlas. El arte tiene derechos y fuentes distintos del código; consulta [`arte/README.md`](../../arte/README.md) antes de redistribuirlo.

## 2. Host nativo Tauri y Rust

```text
src-tauri/src/main.rs
        │
        ▼
src-tauri/src/lib.rs ── comandos Tauri invocados desde web/app.js
        │
        ├── plataforma y versión
        ├── comprobar / instalar actualización (excepto Android)
        └── abrir enlaces permitidos de GitHub Releases
```

- `src-tauri/src/main.rs` arranca la librería `devpal_latam_lib`.
- `src-tauri/src/lib.rs` registra `runtime_platform`, `app_version`, `check_update`, `install_update` y `open_release_url`.
- Tauri carga la Web generada desde `dist/`. `beforeBuildCommand` genera los HTML antes de empaquetar.
- `src-tauri/tauri.conf.json` determina identificador de app, ventana, bundles y clave pública del updater.
- `package.json` es la versión principal que Tauri lee; el generador comprueba que `src-tauri/Cargo.toml` coincida. La versión aparece en UI, updater y releases.

El host filtra los enlaces externos para abrir solo URLs de releases del repositorio esperado. No cambies el identificador `com.wanglingtech.devpal` después de publicar usuarios: Android lo usa para reconocer la misma aplicación y sus actualizaciones.

## 3. Cómo se actualizan las plataformas

### Windows y Linux de escritorio

1. `web/app.js` solicita al comando Rust `check_update`.
2. El plugin updater Tauri consulta el endpoint `releases/latest/download/latest.json` y valida la firma con `plugins.updater.pubkey`.
3. Si hay una versión más nueva, la UI solicita confirmación al usuario.
4. `install_update` vuelve a comprobar que la versión ofrecida siga disponible, descarga e instala el paquete, emite `devpal:update-progress` y reinicia la aplicación.

Los paquetes publicados deben incluir los artefactos y firmas que produce Tauri. No cambies la clave privada del updater sin planear migración: las instalaciones existentes confían en la clave pública ya distribuida.

### Android

El updater nativo del host no instala automáticamente en Android. `check_update` devuelve `None`; la UI consulta GitHub Releases y ofrece descargar el APK. Android abre el instalador del sistema y pide confirmación. Para que el sistema reconozca el APK como actualización y conserve los datos, se deben mantener el mismo `identifier` y la misma clave de firma.

### Web

La Web muestra la versión integrada al generarse y puede consultar la API pública de GitHub Releases. Las actualizaciones se descargan como nuevos HTML; el usuario reemplaza el archivo local o vuelve a obtener la edición publicada. Una copia web local no se sustituye silenciosamente.

### Lanzador GTK legado de Linux

`paleta.py` y `actualizador.py` son una ruta distinta: muestran una ventana GTK, revisan avances de `origin/main` en un clon Git y luego abren `index.html` en el navegador. No son el instalador Tauri ni el updater firmado de AppImage/DEB. Si ambos mecanismos se distribuyen en una misma máquina, documenta cuál instaló el usuario para evitar confundir sus rutas de actualización.

## 4. Fuentes frente a archivos generados

| Fuente que se modifica | Resultado generado |
| --- | --- |
| TSV y proceso de catálogo | `catalogo.json` |
| `web/plantilla.html`, `web/estilos.css`, `web/app.js`, `arte/` | `index.html` |
| `web/descargas.html` | `descargas.html` |
| `index.html`, `descargas.html` | `dist/` antes de compilar Tauri |
| Rust y configuración Tauri | Ejecutables, bundles y updater metadata bajo `src-tauri/target/` |

No edites manualmente los HTML generados para corregir una fuente; cambia la plantilla o script responsable y vuelve a ejecutar `npm run build:web`.
