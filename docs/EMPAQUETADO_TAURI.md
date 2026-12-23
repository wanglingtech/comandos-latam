# Empaquetar una app Tauri 2 para escritorio y Android

Esta guía resume cómo preparar iconos, instaladores y publicaciones de una app Tauri 2. Los nombres de archivos y secretos son ejemplos; adapta los identificadores, las plataformas y los scripts a cada proyecto.

## 1. Preparar el proyecto

Si partes de una carpeta vacía, crea el esqueleto con `npm create tauri-app@latest` y elige el frontend y el gestor de paquetes que usarás. Instala Node.js, Rust y las dependencias nativas de cada plataforma siguiendo los [prerrequisitos de Tauri 2](https://v2.tauri.app/start/prerequisites/). En un proyecto con npm, instala las dependencias con `npm ci`. La configuración de Tauri vive en `src-tauri/tauri.conf.json`; `build.frontendDist` debe apuntar a la carpeta que produce el comando `build.beforeBuildCommand`.

Define un `productName` legible, un `identifier` estable y una versión coherente en `package.json` y `src-tauri/Cargo.toml`. No cambies el identificador de una aplicación ya distribuida: Android, los instaladores y el actualizador lo usan para reconocer la misma app.

## 2. Crear y configurar el icono de marca

Prepara un PNG cuadrado de buena resolución, con transparencia donde corresponda. Genera las variantes multiplataforma con el CLI de Tauri desde la raíz del proyecto:

```sh
npm exec tauri -- icon ./branding/app-icon.png
```

Tauri genera recursos en `src-tauri/icons`: PNG para Linux, ICO para Windows, ICNS para macOS y recursos Android/iOS. En `src-tauri/tauri.conf.json`, configura `bundle.icon` con las variantes de escritorio y establece los formatos que planeas producir en `bundle.targets`. El icono de Android debe quedar disponible en `src-tauri/icons/android`.

Inicializa Android después de generar los iconos, o vuelve a inicializarlo si cambias la imagen:

```sh
npm run app:android:init -- --ci
```

Comprueba que `src-tauri/gen/android/app/src/main/AndroidManifest.xml` referencia `@mipmap/ic_launcher` y que las imágenes de `src-tauri/gen/android/app/src/main/res/mipmap-*` muestran la marca, no iconos predeterminados. Incluye los recursos nativos generados y modificados en el control de versiones; si solo se actualizan los iconos fuente y no los del proyecto Android generado, el APK existente puede conservar el icono anterior.

## 3. Crear instaladores de escritorio

Configura `bundle.targets` según las plataformas que compilarás. Esta aplicación genera:

| Sistema | Formato configurado | Resultado habitual |
| --- | --- | --- |
| Windows | `nsis` | Instalador `.exe` |
| Linux | `appimage`, `deb` | AppImage y paquete `.deb` |
| macOS | `dmg` | Imagen instalable `.dmg` |

Ejecuta `npm run app:build` en el sistema o runner correspondiente. Tauri produce los archivos bajo `src-tauri/target/release/bundle/`. Usa un runner de Windows para Windows, uno de Linux para Linux y uno de macOS para macOS; cada sistema necesita sus dependencias nativas. Para distribuir macOS fuera de un entorno de desarrollo, prepara firma de código y notarización de Apple: generar un DMG por sí solo no evita las advertencias de Gatekeeper.

## 4. Crear y firmar un APK

Instala Java, Android SDK, Android NDK y los targets Android de Rust según los prerrequisitos de Tauri. Inicializa el proyecto nativo una vez con `npm run app:android:init`; después compila el APK:

```sh
npm run app:android:apk
```

Un APK generado sin keystore de release no está firmado para distribución ni puede actualizar una instalación firmada existente. Crea y conserva una sola clave de release para la vida de la app:

```sh
keytool -genkeypair -v -keystore release.jks -alias app-release \
  -keyalg RSA -keysize 2048 -validity 10000
base64 < release.jks | tr -d '\n'
```

Guarda el resultado de Base64, sin comillas ni texto extra, como `ANDROID_KEY_BASE64`; configura también `ANDROID_KEY_ALIAS` y `ANDROID_KEY_PASSWORD` en los secretos del entorno de compilación. La compilación automatizada escribe `keystore.properties` y decodifica el archivo temporalmente. No subas el keystore, sus contraseñas ni `keystore.properties` al repositorio.

Para que Android instale el APK nuevo como actualización, conserva el mismo `identifier`/`applicationId` y la misma clave, incrementa la versión SemVer del proyecto y `bundle.android.versionCode` en `src-tauri/tauri.conf.json`, y verifica que el código generado sea mayor que el de la versión instalada. Este proyecto usa `versionCode: 1002` para `0.1.2`; aumenta ese número en cada publicación Android. Conserva una copia segura de la clave: perderla impide publicar actualizaciones compatibles para esa instalación.

## 5. Firmar el actualizador de escritorio

La firma de los paquetes de actualización de Tauri es independiente del keystore Android y de la firma/notarización de Apple. Genera un par de claves del actualizador fuera del repositorio:

```sh
npm exec tauri -- signer generate --write-keys ~/.tauri/app.key
```

Guarda el contenido de la clave privada como `TAURI_SIGNING_PRIVATE_KEY` en los secretos del CI. Si la protegiste con contraseña, configura `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`. El valor de `plugins.updater.pubkey` en la configuración debe ser el contenido de la clave pública `.pub` correspondiente. Nunca publiques la clave privada.

## 6. Publicar con GitHub Actions

Usa una matriz de runners que compile cada sistema de forma nativa y añade el runner Linux con `mobile: android` y `args: --apk` para el APK. El workflow de este repositorio está en `.github/workflows/release.yml`; puede servir como referencia para instalar dependencias, configurar Java/Android SDK/NDK, preparar el keystore, ejecutar `tauri-action` y adjuntar los artefactos a una release.

Configura en GitHub los secretos requeridos por los trabajos que habilites: `TAURI_SIGNING_PRIVATE_KEY`, los secretos Android y, para macOS distribuible, las credenciales de firma/notarización de Apple que requiera el proceso elegido. El workflow de este repositorio construye Linux, Windows, macOS y Android; el DMG actual no está firmado ni notarizado por Apple.

Publica una versión nueva con una etiqueta SemVer `vX.Y.Z` que coincida con las versiones del proyecto (`package.json` y `src-tauri/Cargo.toml`). Cada APK que deba instalarse sobre una versión previa también necesita un `versionCode` mayor. No reutilices una etiqueta o una versión ya publicada para reemplazar un instalador y esperar que Android lo acepte como actualización.

## Referencias

- [Prerrequisitos de Tauri 2](https://v2.tauri.app/start/prerequisites/)
- [Iconos de Tauri](https://v2.tauri.app/develop/icons/)
- [Android en Tauri](https://v2.tauri.app/develop/mobile/)
- [Actualizador de Tauri](https://v2.tauri.app/plugin/updater/)
