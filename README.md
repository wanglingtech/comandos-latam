# 桜 DevPal LATAM · Paleta de comandos de software

Paleta offline en español para buscar comandos por tarea, leer qué hacen y adaptar los ejemplos antes de copiarlos. Incluye Git, JavaScript, TypeScript, Python, Docker, Kubernetes, AWS, Google Cloud, Terraform, Ansible y bases de datos como PostgreSQL, SQLite, MySQL/MariaDB y Redis, además de frameworks y gestores de paquetes de Linux, Windows, macOS y Termux. Las recetas indican el entorno al que pertenecen: consulta desde cualquier sistema, pega solo en la herramienta correspondiente.

## Documentación del proyecto

- [Índice de documentación](docs/markdown/README.md)
- [Empaquetado, firmas y releases multiplataforma](docs/markdown/01-empaquetado-y-releases.md)
- [Arquitectura y flujo de actualización](docs/markdown/02-arquitectura-y-funcionamiento.md)
- [Mantenimiento y próximos pasos](docs/markdown/03-mantenimiento-y-mejoras.md)
- [Licencia y alcance de los derechos](docs/markdown/04-licencia-y-derechos.md)
- [Licencia propietaria](LICENSE)

El código y la documentación originales se publican bajo los términos de la licencia propietaria de este repositorio. Los componentes, comandos, marcas e imágenes de terceros conservan sus propios derechos y licencias; consulta también [la nota sobre el arte](arte/README.md).

**Windows, macOS, Linux y Android:** descarga el repositorio como ZIP desde GitHub, extráelo y abre `index.html` en un navegador moderno. Es un único archivo autónomo, sin servidor, instalación ni conexión. En Android usa «Abrir con» un navegador que admita archivos HTML locales. Elige una categoría, busca por tarea y selecciona cualquier fila: el comando aparece en el editor para copiarlo con el botón o Enter. Puedes editarlo y restaurar el original. Si el navegador bloquea el portapapeles, el texto queda seleccionado para copiarlo manualmente.

**Aplicación de escritorio en Linux:** con Python 3, PyGObject y GTK 3 instalados, ejecuta `./paleta.py`. Muestra una pantalla de inicio y actualización, y después abre el `index.html` actualizado en el navegador predeterminado. En la instalación original de COSMIC también aparece como *DevPal LATAM* con el atajo **Ctrl+Alt+K**.

Al iniciar desde un clon Git limpio, el lanzador comprueba `origin/main` y aplica solo avances rápidos; nunca sobrescribe cambios locales ni resuelve divergencias automáticamente. Si no hay Git, remoto, conexión o autenticación, abre la copia local e informa el motivo. Para instalar esta función por primera vez, ejecuta `git pull --ff-only origin main` desde la carpeta del clon; después comprueba cambios en cada inicio.

### Aplicaciones web, Android y escritorio

La app Tauri 2 reutiliza la misma interfaz y catálogo en Web, Android y escritorio Windows/Linux. Muestra una pantalla de inicio con el logo y confirma antes de actualizar. Instala Node.js 22, Rust y las dependencias del sistema indicadas por [Tauri](https://v2.tauri.app/start/prerequisites/), y ejecuta `npm ci`; después usa `npm run build:web`, `npm run app:dev` o `npm run app:build`. Crear bundles de escritorio firmados requiere la clave local del actualizador. En Android, ejecuta primero `npm run app:android:init` y luego `npm run app:android:apk`; sin keystore de firma, el APK local se genera sin firmar y no es instalable. Los paquetes de escritorio incluyen NSIS para Windows y AppImage/DEB para Linux.

La app compara SemVer antes de ofrecer una actualización; si la misma versión o una más nueva ya está instalada, no vuelve a ofrecer su instalador. Windows y Linux AppImage usan el actualizador firmado; DEB se actualiza descargando e instalando la versión publicada. Android abre el APK nuevo para que el instalador del sistema actualice la app existente, no cree otra: conserva el mismo identificador y firma el APK con el mismo keystore en cada release. La Web informa la versión y permite descargar el HTML actualizado, que debe reemplazar la copia local.

Cada publicación se inicia al subir una etiqueta SemVer `vX.Y.Z`. Antes, sincroniza la versión de `package.json` y `src-tauri/Cargo.toml` (por ejemplo, con `npm version patch --no-git-tag-version` y el mismo cambio en Cargo.toml); Tauri lee la versión desde `package.json`. El workflow `.github/workflows/release.yml` valida la etiqueta, construye los paquetes, firma el actualizador de escritorio y los publica en GitHub Releases. Configura en los secretos del repositorio `TAURI_SIGNING_PRIVATE_KEY` (el contenido de `~/.tauri/devpal-latam.key`); configura `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` solo si la clave privada se creó con una contraseña no vacía. El campo `plugins.updater.pubkey` debe coincidir con el contenido Base64 de `~/.tauri/devpal-latam.key.pub`. Conserva la clave privada fuera de GitHub y del repositorio. Para Android, configura además `ANDROID_KEY_BASE64`, `ANDROID_KEY_ALIAS` y `ANDROID_KEY_PASSWORD`. La clave Android debe conservarse entre releases para permitir actualizar la misma instalación. Sin esos secretos, el workflow Android no puede generar un APK instalable y firmado.

La página `descargas.html` detecta APK, EXE y AppImage disponibles en el release más reciente; también permite abrir la versión Web offline. Publica el sitio como Pages usando `index.html` y `descargas.html` desde la raíz, o descarga ambos archivos como parte de la versión web.

Usa los filtros **Angular**, **Ionic**, **React**, **Expo**, **Vitest**, **Playwright** y otros frameworks para encontrar sus recetas. **GitHub Copilot** reúne ejemplos de su CLI actual; **IA / LLM CLI** agrupa asistentes de terminal. **Red · diagnóstico** reúne consultas locales de DNS y conectividad e indica el sistema cuando corresponde. En **Paquetes · npm/pnpm/npx** se distingue entre instalar una biblioteca y ejecutar una herramienta temporal. Las recetas de instalación son plantillas: sustituye `nombre-paquete` por el nombre del paquete que quieres instalar. En las recetas manuales de infraestructura y bases de datos se advierte cuando el ejemplo puede modificar recursos o datos; comprueba siempre la cuenta, el contexto y el destino.

Marca comandos con **☆** para encontrarlos en **Favoritos**; los comandos copiados aparecen en **Recientes**. Esas listas y los ajustes se guardan en el navegador. También puedes navegar con ↑/↓, abrir la búsqueda con `/` o Ctrl+K y alternar favoritos con `F`.

El engranaje permite ajustar la opacidad del fondo, desactivar el resaltado de sintaxis, comprobar actualizaciones y abrir las descargas. La interfaz se adapta a pantallas pequeñas, respeta movimiento reducido y virtualiza la lista para mantenerla ágil aunque el catálogo crezca.

**Categoría** abre un panel desplazable con todas las categorías: escribe parte del nombre para reducir la lista, elige con clic o con las flechas y Enter. El filtro de categorías no altera tu búsqueda de comandos.

**Rotar imágenes** alterna los fondos de `arte/fondos` y los PNG de `arte/logos` cada 18 segundos. Puedes aportar variantes para `mobile`, `tablet` y `desktop`; cada grupo usa los mismos nombres base (por ejemplo, `rias-1.webp`) y el sitio selecciona el grupo según el ancho de pantalla. Los fondos que ya están directamente en `arte/fondos` se usan como variante predeterminada. El logo aparece en la cabecera y, al rotar, como icono de la pestaña. Desmarca la casilla para dejar el fondo y el logo fijos. La web pausa el reloj al ocultar la pestaña y respeta la preferencia de movimiento reducido. Publica únicamente imágenes con derechos de uso y atribución verificados.

### Mantener el catálogo

- Añade recetas manuales a `recetas/*.tsv`: **categoría**, **comando**, **descripción** (tres campos separados por tabuladores). Incluye versión o plataforma si cambia la sintaxis; indica si un ejemplo modifica producción, un paquete o una base.
- Las recetas originales están en `recetas.tsv`. El generador prioriza las recetas manuales y deduplica por categoría y comando. No edites `catalogo.json` ni `index.html` a mano.
- La plantilla, los estilos y la lógica web viven en `web/plantilla.html`, `web/estilos.css` y `web/app.js`; el generador los integra en el HTML autónomo.
- Regenera `catalogo.json` con las fuentes indicadas en [FUENTES.md](FUENTES.md) y después ejecuta `python3 web/generar.py` para actualizar `index.html`. Incluye los archivos generados en el mismo commit que sus fuentes.
- El diseño Sakura usa CSS y un paisaje vectorial decorativo en la cabecera; los fondos y logos son archivos locales incluidos en `arte/` (véase [arte/README.md](arte/README.md)). No descarga imágenes, fuentes ni scripts al abrirse.
- La pantalla GTK de actualización usa una sola imagen de fondo; la web guarda dos capas visibles y pausa la rotación cuando la pestaña está oculta.
