# Empaquetado, firma y releases multiplataforma

Esta guía documenta el flujo que usa DevPal LATAM. La configuración de la rama de publicación compila Web, Linux, Windows, macOS y Android. El DMG de macOS aún requiere firma/notarización y validación en un Mac antes de anunciarse como instalador listo para distribución.

## 1. Qué produce el flujo actual

El flujo [`.github/workflows/release.yml`](../../.github/workflows/release.yml) se activa al subir una etiqueta `v*.*.*`. Primero valida que la etiqueta coincida con la versión de `package.json`, compila la Web y comprueba la presencia de secretos. Después ejecuta una matriz:

| Runner | Entrega actual | Notas |
| --- | --- | --- |
| `ubuntu-22.04` | AppImage y DEB, artefactos `.sig`, `latest.json`, `index.html` y `descargas.html` | El updater de Tauri firma los artefactos de actualización. |
| `windows-latest` | Instalador NSIS `.exe` y artefactos `.sig` | La firma del updater no equivale a firma Authenticode de Microsoft. |
| `macos-latest` | DMG | La firma/notarización de Apple todavía no está configurada. |
| `ubuntu-22.04` con Android | APK universal | Usa Java 21, Android SDK, NDK `27.2.12479018` y el keystore de release. |

GitHub añade también los archivos de código fuente `.zip` y `.tar.gz`. La página del release es la distribución oficial; los archivos de CI no deben copiarse a otro release a mano.

## 2. Herramientas y preparación

- Node.js 22 y npm, para ejecutar los scripts y la CLI de Tauri.
- Rust estable, instalado con `rustup`, para compilar el host nativo.
- Dependencias por plataforma según los [prerrequisitos oficiales de Tauri 2](https://v2.tauri.app/start/prerequisites/).
- Linux CI instala `libwebkit2gtk-4.1-dev`, `libappindicator3-dev`, `librsvg2-dev`, `patchelf` y `xdg-utils`.
- Android CI instala Java 21, SDK y NDK `27.2.12479018`; no reutilices una instalación local sin verificar las versiones requeridas.
- Windows debe compilarse en Windows; Linux en Linux. Para macOS se necesita un runner macOS o una Mac.

Instala dependencias JS una vez desde la raíz:

```sh
npm ci
```

Genera la Web que Tauri empaqueta:

```sh
npm run build:web
```

## 3. Claves y secretos: una configuración por aplicación

Configura los secretos desde **Settings → Secrets and variables → Actions** del repositorio que publica la app. Los secretos no se comparten entre repositorios por defecto; cada producto debe tener su propio keystore Android y su propio par de claves del updater. No incluyas claves, contraseñas, `keystore.properties` ni certificados en Git.

### Actualizador Tauri para escritorio

Genera el par una sola vez y conserva la clave privada en una ubicación segura y respaldada:

```sh
mkdir -p "$HOME/.tauri"
chmod 700 "$HOME/.tauri"
npm run tauri signer generate -- -w "$HOME/.tauri/devpal-latam.key"
```

El comando crea la clave privada `.key` y la pública `.key.pub`.

En este repositorio, `plugins.updater.pubkey` contiene la representación Base64 del archivo público `.pub`; genera el valor correspondiente a tu propio par de claves y actualiza la configuración de esa app:

```sh
# Linux
base64 -w 0 "$HOME/.tauri/devpal-latam.key.pub"; printf '\n'
```

```sh
# macOS
base64 -i "$HOME/.tauri/devpal-latam.key.pub" | tr -d '\n'; printf '\n'
```

```powershell
# PowerShell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\.tauri\devpal-latam.key.pub"))
```

Al reutilizar la guía en otro producto, cambia el nombre de archivo y configura la clave pública derivada del par de claves de ese producto; no reutilices ciegamente la clave de DevPal.

| Dato | Ubicación/uso |
| --- | --- |
| `TAURI_SIGNING_PRIVATE_KEY` | Secreto con el contenido de la clave privada `.key`. Nunca lo publiques ni lo pegues en chats. |
| `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` | Solo necesario si la clave privada se generó con contraseña no vacía. Para la clave actual de este proyecto se confirmó que no hace falta. |
| Clave pública del updater | `plugins.updater.pubkey` en `src-tauri/tauri.conf.json`. Debe coincidir con la representación Base64 del archivo `.pub`; es contenido público, no la clave privada. |

La clave privada correspondiente debe mantenerse igual para todas las versiones de la misma app: perderla o cambiarla impide verificar actualizaciones para usuarios existentes. El formato configurado aquí corresponde a la clave pública Tauri; no pegues una ruta de archivo como valor de `pubkey`. Consulta la [guía oficial del updater](https://v2.tauri.app/plugin/updater/).

### Firma del APK Android

El keystore firma la app Android. Mantén el mismo archivo y contraseña entre releases de la misma aplicación, porque Android exige continuidad de firma para actualizar una instalación existente. Usa un keystore separado para cada aplicación distinta. No regeneres el keystore de producción ni lo subas al repositorio.

Ejemplo inicial en Linux/macOS; `keytool` solicita las contraseñas de forma interactiva:

```sh
mkdir -p "$HOME/.tauri"
chmod 700 "$HOME/.tauri"
umask 077
keytool -genkeypair -v \
  -keystore "$HOME/.tauri/devpal-android.jks" \
  -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 \
  -alias devpal-upload \
  -dname "CN=DevPal LATAM,OU=ORGANIZACION,O=ORGANIZACION,L=CIUDAD,ST=REGION,C=PE"
```

Reemplaza los datos de ejemplo por los de tu app. `C` es un código de país ISO de dos letras, por ejemplo `PE`; no es el prefijo telefónico. Usa la misma contraseña para el keystore y la clave del alias si la pipeline recibirá una sola contraseña.

| Secreto | Valor esperado por este workflow |
| --- | --- |
| `ANDROID_KEY_BASE64` | Contenido Base64 de todo el archivo `.jks`, en una sola línea, sin comillas, prompts ni texto adicional. |
| `ANDROID_KEY_ALIAS` | Alias creado en `keytool`; en este proyecto es `devpal-upload`. |
| `ANDROID_KEY_PASSWORD` | Contraseña de la clave del alias; en este proyecto se configuró igual que la del keystore. |

Genera el Base64 sin crear otra copia en el repo:

```sh
# Linux
base64 -w 0 "$HOME/.tauri/devpal-android.jks"; printf '\n'
```

En macOS:

```sh
base64 -i "$HOME/.tauri/devpal-android.jks" | tr -d '\n'; printf '\n'
```

En PowerShell:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\.tauri\devpal-android.jks"))
```

Copia solo la cadena Base64 al secreto `ANDROID_KEY_BASE64`. No copies el prompt de la terminal ni compartas el valor en el chat. La pipeline decodifica el secreto en un archivo temporal y crea `src-tauri/gen/android/keystore.properties`; ese archivo debe permanecer local/temporal e ignorado por Git.

`GITHUB_TOKEN` lo entrega GitHub Actions automáticamente; el workflow declara `contents: write`. No crees un secreto personal con ese nombre.

## 4. Compilación local

Los comandos se ejecutan desde la raíz del proyecto:

```sh
# Web autónoma y preparación de frontend
npm run build:web

# Ejecutar la aplicación Tauri
npm run app:dev

# Build de escritorio para el sistema operativo anfitrión
npm run app:build
```

Los bundles de escritorio locales aparecen bajo `src-tauri/target/release/bundle/`.

Para Android, inicializa el proyecto nativo una vez y luego compila. El proyecto configura el `versionCode` explícitamente en `bundle.android.versionCode`; increméntalo en cada publicación además de sincronizar la versión SemVer:

```sh
npm run app:android:init
npm run app:android:apk
```

El APK local no queda firmado solo por ejecutar esos comandos. Para firmarlo, configura localmente `src-tauri/gen/android/keystore.properties` con `keyAlias`, `password` y `storeFile`, usando las credenciales de tu keystore. No lo compartas ni lo confirmes en Git. En GitHub Actions esa configuración se crea a partir de secretos y el resultado publicado es un APK universal firmado.

### Responsive móvil y scroll global

La app usa un contenedor de altura completa en escritorio y una lista de comandos con scroll propio. Un teléfono en horizontal puede tener un ancho CSS mayor que el breakpoint móvil por ancho; si solo se adapta por `max-width`, puede conservar `overflow: hidden` y bloquear el scroll del documento aunque la lista siga desplazándose.

En este proyecto, `web/estilos.css` habilita el flujo vertical para orientación horizontal de poca altura y limita la lista para conservar su scroll interno:

```css
@media (orientation: landscape) and (max-height: 600px) {
  body { overflow-x: hidden; overflow-y: auto; }
  .app-shell { height: auto; min-height: 100dvh; }
  .lista-viewport { max-height: min(38dvh, 220px); }
}
```

Al cambiar el layout, prueba la página completa y la lista como dos áreas de scroll separadas. Los casos comprobados para este arreglo son `844×390`, `896×414`, `390×844` y `1365×768`: el footer debe ser alcanzable, no debe aparecer scroll horizontal y la lista debe mantener su desplazamiento interno. Repite la rotación dentro del APK/WebView real antes de considerar validada una corrección móvil.

## 5. Versionar y publicar

Antes de fusionar el PR de una versión nueva:

1. Actualiza la versión SemVer en `package.json` y `src-tauri/Cargo.toml` con el mismo valor, por ejemplo `0.1.4`. Puedes usar `npm version patch --no-git-tag-version` para actualizar `package.json`.
2. Si publicarás Android, incrementa `bundle.android.versionCode` en `src-tauri/tauri.conf.json`. Debe ser mayor que el de la APK instalada; este proyecto usa `1003` para `v0.1.3`, así que la versión siguiente debe usar al menos `1004`.
3. Ejecuta las comprobaciones y confirma en el PR los cambios fuente, archivos generados y lockfiles que correspondan:

   ```sh
   npm run build:web
   cargo check --manifest-path src-tauri/Cargo.toml
   git diff --check
   ```

4. Espera a que las comprobaciones del PR terminen correctamente y fusiónalo en `main`.

### Publicar desde la página de GitHub

Haz estos pasos **una sola vez por versión**, después de confirmar el merge:

1. Abre la rama `main` en **Code**. Confirma que el último commit incluye el merge y que `package.json` y `src-tauri/Cargo.toml` muestran la versión que vas a publicar. Para Android, confirma también que `bundle.android.versionCode` aumentó.
2. Abre **Releases → Draft a new release**.
3. En **Choose a tag**, escribe `vX.Y.Z` (por ejemplo, `v0.1.4`) y selecciona **Create new tag**. En el cuadro que aparece, confirma el nombre y pulsa **Create**. En **Target**, deja `main`. GitHub indica que la etiqueta se creará desde ese destino al publicar.
4. En **Release title**, escribe `DevPal LATAM vX.Y.Z`.
5. En **Release notes**, puedes pulsar **Generate release notes** o escribir un resumen breve. No hace falta adjuntar instaladores: los jobs de Actions los suben al mismo release.
6. En las opciones de publicación, deja **Set as a pre-release** desmarcado y selecciona **Set as the latest release** (normalmente ya viene seleccionado).
7. Pulsa **Publish release**. Esto publica la etiqueta y dispara automáticamente el workflow; no crees la etiqueta por separado ni publiques una segunda release para la misma versión.

### Comprobar la compilación y descargar Android

1. Abre **Actions → Publicar DevPal LATAM** y entra en la ejecución de la etiqueta `vX.Y.Z`. Debe corresponder al commit del merge en `main`.
2. Espera a que `validate` y todos los jobs de plataforma terminen en verde. Para este proyecto, revisa especialmente `release (ubuntu-22.04, android, --apk)`. No descargues una APK mientras ese job siga ejecutándose o haya fallado.
3. Vuelve a **Releases → DevPal LATAM vX.Y.Z** y confirma que aparecieron los instaladores y un archivo `.apk`. Descarga el APK adjunto a **esa versión**, no uno de un release anterior.
4. Abre el APK descargado en Android y confirma la actualización cuando el sistema lo solicite. Para actualizar la app instalada deben coincidir su identificador y su firma; el `versionCode` nuevo debe ser mayor. Si Android dice que el paquete no es compatible o no se pudo instalar, no desinstales la app para forzarlo: revisa la versión descargada, la clave de firma y el `versionCode` para conservar los datos de la instalación existente.

El job `validate` comprueba que los secretos estén configurados y que `ANDROID_KEY_BASE64` sea Base64 válido; eso por sí solo no demuestra que sea el mismo keystore de la APK anterior. Conserva el keystore original y verifica la instalación como actualización en un dispositivo que tenga la versión anterior.

Si un job falla, abre sus detalles para ver el paso que falló. Si solo corregiste un secreto, actualízalo en **Settings → Secrets and variables → Actions** y usa **Re-run failed jobs** cuando la ejecución haya terminado; no publiques otra versión por un secreto mal copiado. Si hace falta cambiar el código del workflow, prepara y fusiona una versión nueva con una etiqueta nueva. No muevas ni reutilices una etiqueta ya publicada.

### Si Base64 devuelve `invalid input`

`ANDROID_KEY_BASE64` puede incluir texto extraño copiado desde el terminal, como un `%` del prompt, comillas o caracteres adicionales. Regenera la cadena con el comando correspondiente al sistema, reemplaza el secreto directamente en GitHub y vuelve a ejecutar el job fallido. Nunca muestres el secreto para diagnosticarlo.

## 6. Firma de macOS e iOS

El workflow genera un DMG de macOS en `macos-latest`, pero el artefacto no está firmado ni notarizado por Apple. Antes de distribuirlo ampliamente, planifica y valida:

1. Configura firma y notarización de Apple; requiere certificados/cuenta apropiados. Guarda certificado `.p12` codificado y contraseñas solo como secretos de Actions.
2. Revisa los artefactos que Tauri genera para la distribución y para el updater; conserva sus firmas y metadata en el mismo release.
3. Prueba instalación, primera apertura, actualización desde una versión anterior y ejecución en un Mac limpio, tanto Apple Silicon como Intel si ambos se pretenden soportar.

Entre los valores de firma/notarización documentados por Tauri están `APPLE_CERTIFICATE` (P12 codificado en Base64), `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY` y, según el método de notarización, `APPLE_ID`, `APPLE_PASSWORD` y `APPLE_TEAM_ID` o `APPLE_API_ISSUER`, `APPLE_API_KEY` y `APPLE_API_KEY_PATH`. Se configuran en el job macOS como secretos/variables; `APPLE_API_KEY_PATH` debe apuntar a un archivo temporal creado durante el job. No todos los métodos requieren todos los valores.

La guía oficial de Tauri documenta [firma y notarización para macOS](https://v2.tauri.app/distribute/sign/macos/). Sigue esa guía al diseñar el job; no agregues secretos de Apple hasta tener cuenta y certificado configurados.

Para iOS se requiere un job separado en macOS, Xcode, provisioning/signing de Apple y distribución adecuada (TestFlight/App Store o mecanismo interno). No reutilices el flujo APK ni declares iOS disponible hasta probarlo.

## 7. Seguridad de releases

- No publiques archivos `.key`, `.jks`, `.p12`, `.mobileprovision`, contraseñas ni `keystore.properties`.
- Conserva copias de seguridad cifradas de las claves fuera del repositorio.
- Mantén la misma identidad Tauri y el mismo keystore Android para las actualizaciones de ese producto.
- Los `.sig` del updater verifican los artefactos de actualización de Tauri; no son una certificación de seguridad del código ni un certificado Authenticode de Windows.
- Comprueba el tag, la versión, el repositorio y los assets antes de anunciar una descarga.
