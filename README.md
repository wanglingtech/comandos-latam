<p align="center">
  <img src="arte/logos/logo-2.png" width="190" alt="Logo de DevPal LATAM">
</p>

<h1 align="center">桜 DevPal LATAM</h1>

<p align="center">
  <strong>Tu paleta de comandos, lista para acompañarte en cada proyecto.</strong><br>
  Busca, entiende, adapta y copia comandos de desarrollo en español, incluso sin conexión.
</p>

<p align="center">
  <a href="https://github.com/wanglingtech/comandos-latam/releases/latest">
    <img src="https://img.shields.io/github/v/release/wanglingtech/comandos-latam?style=for-the-badge&color=bd1748" alt="Última versión publicada">
  </a>
  <img src="https://img.shields.io/badge/Tauri-2-24C8DB?style=for-the-badge" alt="Desarrollada con Tauri 2">
  <img src="https://img.shields.io/badge/Modo-offline-7B2CBF?style=for-the-badge" alt="Disponible sin conexión">
</p>

<p align="center">
  <a href="https://github.com/wanglingtech/comandos-latam/releases/latest"><strong>⬇ Descargar última versión</strong></a>
  · <a href="docs/markdown/README.md"><strong>📚 Ver documentación</strong></a>
  · <a href="index.html"><strong>🚀 Abrir versión web</strong></a>
</p>

<p align="center">
  <img src="arte/logos/logo-1.png" width="82" alt="Variante de logo DevPal LATAM 1">
  <img src="arte/logos/logo-3.png" width="82" alt="Variante de logo DevPal LATAM 3">
  <img src="arte/logos/logo-4.png" width="82" alt="Variante de logo DevPal LATAM 4">
  <img src="arte/logos/logo-5.png" width="82" alt="Variante de logo DevPal LATAM 5">
  <img src="arte/logos/logo-6.png" width="82" alt="Variante de logo DevPal LATAM 6">
</p>

## Conoce DevPal LATAM

DevPal LATAM es una paleta offline en español para buscar comandos por tarea, entender para qué sirven y adaptar los ejemplos antes de copiarlos. Reúne herramientas y frameworks de desarrollo en una interfaz rápida, accesible y preparada para crecer.

El catálogo incluye Git y GitHub, JavaScript, TypeScript, Python, Docker, Kubernetes, AWS, Google Cloud, Terraform, Ansible, PostgreSQL, SQLite, MySQL/MariaDB, Redis y más. Las recetas indican el entorno al que pertenecen: puedes consultar desde cualquier sistema y ejecutar el comando en la herramienta correspondiente.

## Lo que puedes hacer

- **Encontrar comandos rápido:** busca por tarea o filtra el catálogo por categoría.
- **Probar antes de usar:** selecciona una receta para abrirla en el editor, adaptarla y restaurar el ejemplo original.
- **Copiar con facilidad:** usa el botón de copia o Enter; si el navegador bloquea el portapapeles, el texto queda seleccionado.
- **Guardar lo importante:** marca favoritos y consulta los comandos recientes; estas listas y preferencias se guardan en el navegador.
- **Navegar con teclado:** usa ↑/↓, `/` o Ctrl+K para buscar y `F` para alternar favoritos.
- **Explorar categorías cómodamente:** busca categorías por nombre y selecciónalas con clic o con las flechas y Enter, sin perder la búsqueda de comandos.
- **Ajustar la experiencia:** configura opciones de interfaz, revisa actualizaciones y abre las descargas desde el menú de ajustes.
- **Usarlo en distintas pantallas:** la interfaz se adapta a móviles, respeta movimiento reducido y virtualiza la lista para seguir ágil con catálogos grandes.
- **Usarlo sin conexión:** la edición web se genera como un HTML autónomo, sin servidor ni recursos remotos al abrirse.

### Cobertura del catálogo

Además de herramientas de desarrollo y bases de datos, el catálogo incluye filtros para **Angular**, **Ionic**, **React**, **Expo**, **Vitest** y **Playwright**. **GitHub Copilot** reúne ejemplos de su CLI; **IA / LLM CLI** agrupa asistentes de terminal; **Red · diagnóstico** incluye consultas de DNS y conectividad e indica el sistema cuando corresponde.

En **Paquetes · npm/pnpm/npx** se distingue entre instalar una biblioteca y ejecutar una herramienta temporal. Las recetas de instalación son plantillas: sustituye `nombre-paquete` por el nombre que necesitas. Los ejemplos de infraestructura y bases de datos advierten si pueden modificar recursos o datos; revisa siempre cuenta, contexto y destino antes de ejecutarlos.

## Elige cómo usarlo

| Plataforma | Cómo empezar |
| --- | --- |
| **Web offline** | Descarga el repositorio como ZIP, extráelo y abre `index.html` en un navegador moderno. En Android, usa un navegador compatible con archivos HTML locales. |
| **Linux · Pop!_OS** | Descarga la AppImage o el paquete DEB desde [Releases](https://github.com/wanglingtech/comandos-latam/releases/latest). También está disponible el lanzador GTK heredado. |
| **Windows** | Descarga el instalador `.exe` desde [Releases](https://github.com/wanglingtech/comandos-latam/releases/latest). |
| **Android** | Descarga el APK universal desde [Releases](https://github.com/wanglingtech/comandos-latam/releases/latest); Android solicitará autorización para instalarlo. |
| **macOS** | El workflow está configurado para crear un DMG; firma y notarización de Apple aún no están configuradas. |

La app Tauri 2 comparte la interfaz y el catálogo en Web, Linux, Windows y Android. En escritorio, Windows y Linux AppImage usan el actualizador firmado; Android abre el APK nuevo para que el instalador del sistema actualice la app existente. Las actualizaciones Android requieren conservar el mismo identificador y keystore de firma entre versiones. El nuevo instalador debe tener un `versionCode` mayor; la rama de actualización configura `0.1.2`/`1002`.

La página [`descargas.html`](descargas.html) detecta los paquetes disponibles en el release más reciente y también permite abrir la versión Web offline. El sitio puede publicarse con `index.html` y `descargas.html` en GitHub Pages.

### Lanzador Linux heredado

Con Python 3, PyGObject y GTK 3 instalados, ejecuta `./paleta.py`. Muestra una pantalla de inicio y actualización y luego abre el `index.html` actualizado en el navegador predeterminado. En la instalación original de COSMIC también aparece como *DevPal LATAM* con el atajo **Ctrl+Alt+K**.

Al iniciar desde un clon Git limpio, el lanzador comprueba `origin/main` y aplica solo avances rápidos; nunca sobrescribe cambios locales ni resuelve divergencias automáticamente. Si no hay Git, remoto, conexión o autenticación, abre la copia local e informa el motivo. Para habilitar la actualización desde Git por primera vez, ejecuta `git pull --ff-only origin main` desde la carpeta del clon.

## Desarrollo y catálogo

### Preparar y compilar

Para compilar la app Tauri instala Node.js 22, Rust y las dependencias del sistema indicadas por [Tauri](https://v2.tauri.app/start/prerequisites/). Luego, desde la raíz del proyecto:

```bash
npm ci
npm run build:web
```

Para iniciar la app localmente usa `npm run app:dev`; para generar paquetes de escritorio, `npm run app:build`. En Android, ejecuta primero `npm run app:android:init` y luego `npm run app:android:apk`. El APK local sin el keystore de firma se genera sin firmar y no se puede instalar. Los pasos de configuración de firmas, secretos y releases están en [Empaquetado y releases](docs/markdown/01-empaquetado-y-releases.md).

La [guía paso a paso de empaquetado Tauri](docs/EMPAQUETADO_TAURI.md) documenta desde cero la generación de iconos de marca, APK/keystore, instaladores `.exe`, Linux y DMG de macOS.

### Añadir recetas

- Añade recetas manuales a `recetas/*.tsv` con tres campos separados por tabuladores: **categoría**, **comando** y **descripción**.
- Indica plataforma o versión si cambia la sintaxis; advierte si un ejemplo puede modificar infraestructura, producción o datos.
- Las recetas manuales tienen prioridad y se deduplican por categoría y comando. Las recetas originales están en `recetas.tsv`.
- Regenera `catalogo.json` con las fuentes indicadas en [FUENTES.md](FUENTES.md) y después ejecuta `python3 web/generar.py` para actualizar `index.html`.
- No edites `catalogo.json` ni `index.html` manualmente; incluye los archivos generados en el mismo commit que sus fuentes.

La plantilla, los estilos y la lógica web viven en `web/plantilla.html`, `web/estilos.css` y `web/app.js`. El generador integra esos archivos en el HTML offline.

## Documentación

| Guía | Contenido |
| --- | --- |
| [Índice de documentación](docs/markdown/README.md) | Guías y matriz de plataformas publicadas. |
| [Empaquetado, firmas y releases](docs/markdown/01-empaquetado-y-releases.md) | Builds, secretos, publicación automática y requisitos para otras plataformas. |
| [Arquitectura y funcionamiento](docs/markdown/02-arquitectura-y-funcionamiento.md) | Catálogo, frontend, host Tauri/Rust, actualizaciones y lanzador GTK. |
| [Mantenimiento y mejoras](docs/markdown/03-mantenimiento-y-mejoras.md) | Validación de cambios, flujo de trabajo y próximos pasos. |
| [Licencia y derechos](docs/markdown/04-licencia-y-derechos.md) | Alcance de la licencia del proyecto y materiales excluidos. |

## Tecnologías y estado de publicación

| Entrega | Estado |
| --- | --- |
| Web offline | `index.html` y `descargas.html` se adjuntan al release. |
| Linux escritorio | AppImage y DEB; actualización firmada para AppImage. |
| Windows escritorio | Instalador NSIS `.exe` y artefactos de actualización firmados. |
| Android | APK universal firmado con el keystore del proyecto. |
| macOS | Target DMG y runner `macos-latest` configurados; firma y notarización no configuradas. |
| iOS | No configurado ni publicado por este repositorio. |

El proyecto usa HTML, CSS y JavaScript para la interfaz web, y Tauri 2 con Rust para los paquetes de escritorio y Android. Que Tauri reconozca una plataforma no significa que este repositorio ya genere, firme, pruebe o publique un instalador para ella.

## Licencia y atribuciones

El código y la documentación originales se distribuyen bajo los términos de la [licencia propietaria](LICENSE). Los componentes, comandos, marcas e imágenes de terceros conservan sus propios derechos y licencias; consulta también la [nota sobre el arte](arte/README.md). La cabecera de este README muestra únicamente variantes del logo de DevPal LATAM, no imágenes de fondo.

---

<p align="center">
  Hecho con dedicación por <strong>wanglingtech</strong> · <a href="https://github.com/wanglingtech/comandos-latam/releases/latest">Descarga DevPal LATAM</a>
</p>
