#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde::Serialize;
use tauri::AppHandle;
#[cfg(not(target_os = "android"))]
use tauri::Emitter;
use tauri_plugin_opener::OpenerExt;

#[derive(Serialize)]
struct UpdateInfo {
    version: String,
    notes: String,
    date: Option<String>,
}

#[cfg(not(target_os = "android"))]
#[derive(Serialize, Clone)]
struct UpdateProgress {
    downloaded: usize,
    total: Option<u64>,
}

#[tauri::command]
fn runtime_platform() -> &'static str {
    #[cfg(target_os = "android")]
    {
        "android"
    }
    #[cfg(target_os = "windows")]
    {
        "windows"
    }
    #[cfg(target_os = "linux")]
    {
        "linux"
    }
    #[cfg(target_os = "macos")]
    {
        "macos"
    }
}

#[tauri::command]
fn app_version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

#[tauri::command]
async fn check_update(app: AppHandle) -> Result<Option<UpdateInfo>, String> {
    #[cfg(not(target_os = "android"))]
    {
        use tauri_plugin_updater::UpdaterExt;

        let update = app
            .updater_builder()
            .build()
            .map_err(|error| error.to_string())?
            .check()
            .await
            .map_err(|error| error.to_string())?;
        Ok(update.map(|update| UpdateInfo {
            version: update.version,
            notes: update.body.unwrap_or_default(),
            date: update.date.map(|date| date.to_string()),
        }))
    }
    #[cfg(target_os = "android")]
    {
        let _ = app;
        Ok(None)
    }
}

#[tauri::command]
async fn install_update(app: AppHandle, version: String) -> Result<(), String> {
    #[cfg(not(target_os = "android"))]
    {
        use tauri_plugin_updater::UpdaterExt;

        let update = app
            .updater_builder()
            .build()
            .map_err(|error| error.to_string())?
            .check()
            .await
            .map_err(|error| error.to_string())?
            .ok_or_else(|| "La actualización ya no está disponible.".to_owned())?;
        if update.version != version {
            return Err("La versión disponible cambió; vuelve a comprobarla.".to_owned());
        }

        let progreso_app = app.clone();
        update
            .download_and_install(
                move |descargado, total| {
                    if let Err(error) = progreso_app.emit(
                        "devpal:update-progress",
                        UpdateProgress {
                            downloaded: descargado,
                            total,
                        },
                    ) {
                        eprintln!("No se pudo informar el progreso de actualización: {error}");
                    }
                },
                || {},
            )
            .await
            .map_err(|error| error.to_string())?;
        app.request_restart();
        Ok(())
    }
    #[cfg(target_os = "android")]
    {
        let _ = (app, version);
        Err("En Android, descarga el APK desde la versión publicada.".to_owned())
    }
}

#[tauri::command]
fn open_release_url(app: AppHandle, url: String) -> Result<(), String> {
    const RELEASES: &str = "https://github.com/wanglingtech/comandos-latam/releases/";
    if !url.starts_with(RELEASES) {
        return Err("Solo se permite abrir enlaces de versiones de DevPal LATAM.".to_owned());
    }
    app.opener()
        .open_url(url, None::<&str>)
        .map_err(|error| error.to_string())
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let builder = tauri::Builder::default().plugin(tauri_plugin_opener::init());
    #[cfg(not(target_os = "android"))]
    let builder = builder.plugin(tauri_plugin_updater::Builder::new().build());

    builder
        .invoke_handler(tauri::generate_handler![
            runtime_platform,
            app_version,
            check_update,
            install_update,
            open_release_url
        ])
        .run(tauri::generate_context!())
        .expect("error while running DevPal LATAM");
}
