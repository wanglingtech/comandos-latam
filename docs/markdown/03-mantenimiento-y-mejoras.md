# Mantenimiento y próximos pasos

Esta lista ayuda a que el catálogo crezca sin duplicados y a que cada release siga siendo reproducible.

## 1. Añadir o corregir comandos

1. Busca primero la misma pareja de categoría y comando.
2. Añade recetas manuales en `recetas/*.tsv` con tres campos separados por tabuladores: categoría, comando y descripción.
3. Reutiliza nombres de herramienta existentes y marca claramente sistema operativo, placeholders, efectos destructivos y cambios de producción.
4. Actualiza las fuentes y referencias documentadas en [`FUENTES.md`](../../FUENTES.md) y genera el catálogo siguiendo el proceso del README.
5. Ejecuta `python3 web/generar.py` o `npm run build:web`, según el alcance del cambio.
6. Revisa que el HTML generado incluya la versión correcta y que no haya diferencias inesperadas.

No edites `catalogo.json` o `index.html` a mano para introducir recetas: son resultados del proceso de generación.

## 2. Validación antes de cada commit/release

Comprobaciones que existen en este repositorio:

```sh
npm run build:web
cargo check --manifest-path src-tauri/Cargo.toml
git diff --check
```

Para una modificación de plataforma, prueba además el build nativo en su runner real. La verificación web no demuestra que APK, EXE, AppImage, DEB o DMG se instalen correctamente.

Checklist de release:

- [ ] `package.json`, `package-lock.json`, `src-tauri/Cargo.toml` y `src-tauri/Cargo.lock` representan la misma versión.
- [ ] El HTML fue regenerado y el diff contiene solo cambios esperados.
- [ ] Las claves necesarias están configuradas como secretos en el repositorio correcto.
- [ ] El commit de `main` está publicado antes de crear la etiqueta.
- [ ] El tag coincide exactamente con la versión SemVer.
- [ ] Los jobs de las plataformas objetivo terminan en verde.
- [ ] Los instaladores, firmas y `latest.json` aparecen en el release.
- [ ] Se probó actualizar una instalación anterior, no solo instalar desde cero.

## 3. Principios que evitan errores costosos

- **Identidad:** conserva `com.wanglingtech.devpal` para que las instalaciones existentes puedan actualizarse.
- **Clave Android:** conserva un keystore de release por app; protégelo con copias cifradas fuera del repositorio.
- **Clave updater:** guarda una copia protegida de la privada y conserva la pública en la configuración. No generes otra clave por cada versión.
- **Secretos por producto:** al reutilizar este proceso en otro proyecto, crea secretos y claves nuevos para ese repositorio/app. No compartas llaves entre apps salvo que sea una decisión deliberada.
- **Versionado:** no reutilices ni muevas etiquetas publicadas. Si un cambio requiere nuevo código, crea una versión nueva.
- **Build reproducible:** compila cada plataforma en el sistema recomendado por Tauri. Un runner Linux no sustituye las pruebas de macOS o Windows.
- **Terceros:** registra origen, licencia y permiso de cada imagen, fuente, icono o recurso antes de distribuirlo. El código y el arte no necesariamente tienen los mismos derechos.

## 4. Mejoras recomendadas

1. **macOS:** añadir runner macOS, bundle DMG, firma/notarización y detección de descarga `.dmg` en `web/descargas.html`; probar Intel y Apple Silicon según el soporte deseado.
2. **Pruebas automatizadas:** cubrir el parseo SemVer, selección de assets por plataforma y generación de catálogo/HTML; añadir una prueba de smoke para builds Tauri.
3. **Release checklist automática:** validar el formato del Base64 Android antes de empezar compilaciones costosas y comprobar alias/keystore sin imprimir sus datos.
4. **Distribución web:** decidir si GitHub Releases basta o si se habilita GitHub Pages con dominio y política de despliegue.
5. **Calidad del catálogo:** añadir validación automatizada para TSV de tres columnas, duplicados y descripciones, además de un flujo simple para proponer correcciones.
6. **Actualizaciones:** probar firma, checksum, descargas interrumpidas, falta de red y actualización desde una versión anterior para cada plataforma soportada.
7. **Privacidad y accesibilidad:** documentar almacenamiento local, comportamiento sin conexión, navegación con teclado, lectores de pantalla y pruebas en pantallas pequeñas.
8. **Derechos del arte:** verificar atribución y permisos o reemplazar recursos cuyo autor/licencia no se puedan confirmar antes de una redistribución amplia.

macOS, iOS, GitHub Pages y las pruebas mencionadas no deben marcarse como disponibles hasta que exista una configuración ejecutable y una validación de extremo a extremo.
