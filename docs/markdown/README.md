# Documentación de DevPal LATAM

Esta carpeta explica cómo está organizado el proyecto, cómo se publican sus versiones y qué falta para ampliar el empaquetado. Los pasos describen el estado actual del repositorio; las funciones futuras aparecen señaladas como pendientes.

## Guías

1. [Empaquetado, firma y releases](01-empaquetado-y-releases.md): herramientas, secretos por proyecto, builds locales, flujo de GitHub Actions y requisitos para macOS/iOS.
2. [Arquitectura y funcionamiento](02-arquitectura-y-funcionamiento.md): catálogo, generación web, aplicación Tauri/Rust, actualizaciones y lanzador Linux GTK.
3. [Mantenimiento y mejoras](03-mantenimiento-y-mejoras.md): cómo modificar el catálogo, validar cambios y priorizar el trabajo siguiente.
4. [Licencia y derechos](04-licencia-y-derechos.md): alcance de la licencia propietaria y exclusiones de materiales de terceros.

Para reutilizar el empaquetado Tauri en otros proyectos, consulta la [guía general de escritorio, Android, firma y diseño responsive](../EMPAQUETADO_TAURI.md).

La licencia aplicable está en [`LICENSE`](../../LICENSE). El arte incluido se documenta por separado en [`arte/README.md`](../../arte/README.md).

## Matriz de publicación actual

| Entrega | Estado del flujo actual |
| --- | --- |
| Web offline | `index.html` y `descargas.html` se adjuntan al release. |
| Linux escritorio | AppImage y DEB, con artefactos de actualización firmados. |
| Windows escritorio | Instalador NSIS `.exe` y artefactos de actualización firmados. |
| Android | APK universal firmado con el keystore del proyecto. |
| macOS | DMG generado por `macos-latest`; todavía no está firmado ni notarizado por Apple. |
| iOS | No está configurado ni publicado por este repositorio. |

Que Tauri reconozca una plataforma no significa que el proyecto ya genere, firme, pruebe o publique un instalador para ella.
