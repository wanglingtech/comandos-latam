# 桜 DevPal LATAM · Paleta de comandos de software

Paleta offline en español para buscar comandos por tarea, leer qué hacen y adaptar los ejemplos antes de copiarlos. Incluye Git, JavaScript, TypeScript, Python, Docker, Kubernetes, AWS, Google Cloud, Terraform, Ansible y bases de datos como PostgreSQL, SQLite, MySQL/MariaDB y Redis, además de frameworks y gestores de paquetes de Linux, Windows, macOS y Termux. Las recetas indican el entorno al que pertenecen: consulta desde cualquier sistema, pega solo en la herramienta correspondiente.

**Windows, macOS, Linux y Android:** descarga el repositorio como ZIP desde GitHub, extráelo y abre `index.html` en un navegador moderno. Es un único archivo autónomo, sin servidor, instalación ni conexión. En Android usa «Abrir con» un navegador que admita archivos HTML locales. Elige una categoría, busca por tarea y selecciona cualquier fila: el comando aparece en el editor para copiarlo con el botón o Enter. Puedes editarlo y restaurar el original. Si el navegador bloquea el portapapeles, el texto queda seleccionado para copiarlo manualmente.

**Aplicación de escritorio en Linux:** con Python 3, PyGObject y GTK 3 instalados, ejecuta `./paleta.py`. Muestra una pantalla de inicio y actualización, y después abre el `index.html` actualizado en el navegador predeterminado. En la instalación original de COSMIC también aparece como *DevPal LATAM* con el atajo **Ctrl+Alt+K**.

Al iniciar desde un clon Git limpio, el lanzador comprueba `origin/main` y aplica solo avances rápidos; nunca sobrescribe cambios locales ni resuelve divergencias automáticamente. Si no hay Git, remoto, conexión o autenticación, abre la copia local e informa el motivo. Para instalar esta función por primera vez, ejecuta `git pull --ff-only origin main` desde la carpeta del clon; después comprueba cambios en cada inicio.

Usa los filtros **Angular**, **Ionic**, **React**, **Expo**, **Vitest**, **Playwright** y otros frameworks para encontrar sus recetas. **GitHub Copilot** reúne ejemplos de su CLI actual; **IA / LLM CLI** agrupa asistentes de terminal. **Red · diagnóstico** reúne consultas locales de DNS y conectividad e indica el sistema cuando corresponde. En **Paquetes · npm/pnpm/npx** se distingue entre instalar una biblioteca y ejecutar una herramienta temporal. Las recetas de instalación son plantillas: sustituye `nombre-paquete` por el nombre del paquete que quieres instalar. En las recetas manuales de infraestructura y bases de datos se advierte cuando el ejemplo puede modificar recursos o datos; comprueba siempre la cuenta, el contexto y el destino.

Marca comandos con **☆** para encontrarlos en **Favoritos**; los comandos copiados aparecen en **Recientes**. Esas listas y los ajustes se guardan en el navegador. También puedes navegar con ↑/↓, abrir la búsqueda con `/` o Ctrl+K y alternar favoritos con `F`.

El engranaje permite ajustar la opacidad del fondo y desactivar el resaltado de sintaxis. La interfaz se adapta a pantallas pequeñas, respeta movimiento reducido y virtualiza la lista para mantenerla ágil aunque el catálogo crezca.

**Categoría** abre un panel desplazable con todas las categorías: escribe parte del nombre para reducir la lista, elige con clic o con las flechas y Enter. El filtro de categorías no altera tu búsqueda de comandos.

**Rotar imágenes** alterna los JPEG de `arte/fondos` y los PNG de `arte/logos` cada 18 segundos mientras la versión web está abierta. El logo aparece en la cabecera y, al rotar, como icono de la pestaña. Desmarca la casilla para dejar el fondo y el logo fijos. La web pausa el reloj al ocultar la pestaña y respeta la preferencia de movimiento reducido. La pantalla GTK de actualización muestra un fondo y un logo al iniciar.

### Mantener el catálogo

- Añade recetas manuales a `recetas/*.tsv`: **categoría**, **comando**, **descripción** (tres campos separados por tabuladores). Incluye versión o plataforma si cambia la sintaxis; indica si un ejemplo modifica producción, un paquete o una base.
- Las recetas originales están en `recetas.tsv`. El generador prioriza las recetas manuales y deduplica por categoría y comando. No edites `catalogo.json` ni `index.html` a mano.
- La plantilla, los estilos y la lógica web viven en `web/plantilla.html`, `web/estilos.css` y `web/app.js`; el generador los integra en el HTML autónomo.
- Regenera `catalogo.json` con las fuentes indicadas en [FUENTES.md](FUENTES.md) y después ejecuta `python3 web/generar.py` para actualizar `index.html`. Incluye los archivos generados en el mismo commit que sus fuentes.
- El diseño Sakura usa CSS y un paisaje vectorial decorativo en la cabecera; los fondos y logos son archivos locales incluidos en `arte/` (véase [arte/README.md](arte/README.md)). No descarga imágenes, fuentes ni scripts al abrirse.
- La pantalla GTK de actualización usa una sola imagen de fondo; la web guarda dos capas visibles y pausa la rotación cuando la pestaña está oculta.
