# HYDRA TV OS

Sistema Linux **en vivo (Live USB)** que arranca directo en un modo "Smart TV": lanzador a pantalla completa, YouTube, navegador con Google, reproductor multimedia (Kodi) y ajustes de WiFi/Bluetooth/sonido/pantalla. Base: **Debian 13 "trixie" + sway (Wayland) + Chromium + Firefox ESR + Flatpak**, construido con `live-build`.

> **Estado honesto del proyecto**
> - ✅ Probado aquí: el lanzador (HTML/JS), el demonio `shelld.py` (API, lista blanca, protecciones), la navegación con flechas y la sintaxis de todos los scripts.
> - ⚠️ **No probado aquí:** la construcción de la ISO y el arranque real (el entorno donde se escribió no permite construir ni arrancar una ISO). Es un proyecto reproducible, pero **la primera compilación puede requerir ajustes** (nombres de paquetes, etc.). Revisa `build.log`.
> - ❌ **No incluido:** Google Play Store (ver sección 3), control remoto IR genérico, interfaz de ajustes 100% con mando.

## 1. Elección de base (investigada)

| Opción | Ventajas | Limitaciones reales |
|---|---|---|
| **Debian live + sway + Chromium + Kodi** (elegida) | Ligera, legal, actualizaciones de seguridad, drivers amplios, YouTube funciona en navegador, Kodi para multimedia local, CEC | No ejecuta apps Android; WiFi/Bluetooth se configuran con herramientas simples (teclado/mouse) |
| **Bliss OS** (Android-x86 derivado) | Apps Android reales, interfaz Android | Según fuentes de 2026, el ISO público más usado es 16.9 (Android 13) y las imágenes públicas nuevas están **pausadas**; sin certificación Google, Play Store muestra "dispositivo no certificado"; hardware antiguo (GPU híbridas) con fallos de arranque reportados |
| **Android-x86 original** | — | Proyecto **inactivo**; últimas versiones oficiales antiguas y sin parches de seguridad |
| **Kodi puro (LibreELEC/CoreELEC)** | Muy ligero, excelente como media center | No es un Smart TV general (sin navegador completo ni YouTube TV nativo) |
| **Waydroid sobre Linux** | Android en contenedor sobre este mismo sistema | Requiere kernel con binder y soporte de GPU; Play Services depende de imágenes GApps de terceros (zona gris legal) |

Verifica el estado de Bliss OS antes de decidir: <https://blissos.org>.

## 2. Arquitectura

```
UEFI/BIOS → GRUB/syslinux → kernel + live-boot (squashfs, en RAM/USB)
 → tty1 autologin (usuario "tv") → ~/.profile → hydratv-session → sway (todo fullscreen)
     ├─ workspace 1: Chromium --kiosk → http://127.0.0.1:8765 (lanzador HTML)
     ├─ workspace 2: la app lanzada (YouTube, Navegador, Kodi, WiFi…)
     └─ demonio hydratv-shelld (Python, solo 127.0.0.1):
          sirve el lanzador, lanza SOLO apps de /etc/hydratv/apps.json,
          y vuelve al workspace 1 cuando la app termina
```
Audio: PipeWire · Red: NetworkManager · Bluetooth: BlueZ + blueman · CEC: `cec-utils`.

Carpetas:
- `auto/`, `config/package-lists/`, `config/hooks/` → live-build.
- `config/includes.chroot/etc/hydratv/` → **personalización** (`apps.json`, `theme.json`, `sway.conf`, `theme/`).
- `config/includes.chroot/usr/share/hydratv/launcher/` → interfaz (HTML/CSS/JS).
- `config/includes.chroot/usr/local/lib/hydratv/shelld.py` → demonio.
- `config/includes.chroot/usr/share/plymouth/themes/hydratv/` → animación de arranque.
- `tools/` → logo, prueba del lanzador, grabar USB, prueba en QEMU.

## 3. YouTube, Google y Play Store

- **YouTube:** abre `https://www.youtube.com/tv` (interfaz para TV, navegable con flechas) en Chromium kiosk. No hay app YouTube "oficial" para Linux. Si YouTube TV rechaza tu navegador, puedes añadir un `--user-agent=...` en `apps.json` (verifícalo; Google puede cambiarlo).
- **Google Search:** el tile "Navegador" abre `google.com` en Chromium (con barra de direcciones y pestañas).
- **Play Store:** **no se incluye.** Requiere Android (Bliss OS/Waydroid) y Google Play Services, que son software propietario de Google, no redistribuible en tu ISO, y el dispositivo debe estar certificado por Google. Si la quieres para uso personal, la vía es Bliss OS con variante GApps o Waydroid; revisa los términos de Google. Este proyecto no automatiza ese paso.
- **Netflix:** el tile abre `netflix.com` con **Firefox ESR** en modo kiosco. Netflix exige DRM (Widevine); Chromium de Debian no lo trae, y no he podido verificar si el Firefox ESR de Debian lo descarga y reproduce. Si no reproduce, instala Firefox desde la Tienda (versión Flathub de Mozilla) y cambia el comando del tile en `apps.json` a `["flatpak","run","org.mozilla.firefox","--kiosk","https://www.netflix.com"]`. Netflix en Linux suele limitarse a 720p. Disney+ y similares: mismo problema.
- **Tienda de apps:** pantalla propia que instala apps de una lista curada (`etc/hydratv/store.json`: Spotify, VLC, Kodi, Firefox, Plex, Jellyfin) desde **Flathub** con `flatpak --user`. Al instalarse, la app aparece sola en Aplicaciones con su icono. Necesita internet; **como el sistema es Live, lo instalado se pierde al apagar** (no hay persistencia) y ocupa RAM. Los IDs de Flathub de la lista pueden cambiar: verifícalos con `flatpak search`. Los iconos de apps aún no instaladas se muestran como letra.

## 4. Requisitos mínimos

- CPU x86-64 (Intel/AMD, ~2012 o posterior), **4 GB RAM** (2 GB posible pero justo), USB de **8 GB+** (mejor USB 3.0), salida HDMI.
- Internet: WiFi (firmwares Intel/Realtek/Atheros/Broadcom incluidos) o cable.
- Aceleración de video por VAAPI en Intel/AMD; NVIDIA usa el driver libre `nouveau` (video 4K puede ir lento).
- Teclado/mouse (o mando USB que emule teclado) para configurar WiFi la primera vez.

## 5. Construir la ISO

Necesitas **Debian 13 o Ubuntu reciente** (físico, VM o **WSL2**), ~20 GB libres y internet.

```bash
# Copia el proyecto a tu carpeta personal (NO a /mnt/c en WSL2)
cd ~/hydratv-os
./build.sh                 # tarda 20-60 min; genera HydraTV-OS*.iso + .sha256
./build.sh clean           # limpiar
```
Si falla, mira `build.log` (los errores típicos son un nombre de paquete que cambió; edítalo en `config/package-lists/hydratv.list.chroot`).
Para cambiar el logo antes de compilar: reemplaza los dos `logo.png` (ver `tools/make-logo.py`).

### Alternativa: construir la ISO en la nube (GitHub, gratis)
Sube el proyecto (incluida la carpeta oculta `.github`) a un repositorio de GitHub. En la pestaña **Actions → Construir ISO de HYDRA TV → Run workflow** se construye en sus servidores (30-60 min) y la ISO aparece en **Releases**. No usa tu PC. Si la ISO supera 2 GB se publica en trozos (`.part00`, `.part01`…) que se unen con `copy /b HYDRA-TV-OS.iso.part* HYDRA-TV-OS.iso`. No lo he podido probar desde mi entorno: si falla, el registro de Actions muestra el error.

## 6. Grabar el USB

- **Windows:** [Rufus](https://rufus.ie) → selecciona la ISO → esquema GPT (UEFI) o MBR (BIOS antigua) → al preguntar, elige **modo "Imagen DD"**. O **balenaEtcher**.
- **Linux:** `sudo ./tools/flash-usb.sh HydraTV-OS.iso /dev/sdX` (verifica con `lsblk`; borra todo el USB).
- Prueba previa sin USB: `./tools/test-qemu.sh HydraTV-OS.iso` (o VirtualBox).

## 7. Probar en la PC conectada al TV sin tocar Windows

El sistema es **Live**: corre desde el USB y la RAM, no monta ni escribe tus discos (no hay gestor de archivos ni automontaje). Pasos:
1. Conecta la PC al TV por HDMI y el USB.
2. Reinicia y abre el menú de arranque (F12, F9, F10, Esc o F2 según marca).
3. Elige el USB (opción UEFI si existe). **No instala nada.** Al reiniciar sin USB vuelves a Windows igual que antes.
4. Si no arranca por Secure Boot, desactívalo temporalmente en la BIOS (esta ISO personalizada puede no estar firmada).
5. Los cambios (WiFi, cuentas de YouTube) **se pierden al apagar**; la persistencia no está implementada.

## 8. Uso

Flechas = mover, **Enter** = abrir, **Alt+Inicio / tecla Inicio** = volver al lanzador, **Alt+F4** = cerrar la app, **Ctrl+Alt+F2** = consola. Primera vez: Ajustes → WiFi (`nmtui`: Activar una conexión). Bluetooth: tile Bluetooth (blueman, con mouse). Resolución: tile Pantalla (`wdisplays`, con mouse).

**Control remoto:** los mandos USB/RF que emulan teclado funcionan. Los mandos del TV por HDMI-CEC funcionan solo si el adaptador/GPU soporta CEC (los puertos HDMI de PC normalmente **no**; hace falta un adaptador USB-CEC Pulse-Eight). Esa integración **no está configurada**; `cec-utils` está instalado para probar (`cec-client`).

## 9. Personalización

- Fondo negro por defecto. Iconos: carpeta `usr/share/hydratv/launcher/icons/` (SVG dibujados a mano, **simplificados**; para el logo oficial reemplaza el archivo con el mismo nombre). Colores, nombre, fondo: `etc/hydratv/theme.json` (`background_image`: pon la imagen en `etc/hydratv/theme/` y usa `/theme/mi-fondo.jpg`).
- Apps y atajos: `etc/hydratv/apps.json` (`cmd` = comando real; solo se ejecuta lo que esté en este archivo).
- Logo: `etc/hydratv/theme/logo.png` (bienvenida y cabecera) y `usr/share/plymouth/themes/hydratv/logo.png` (animación de arranque). Se muestra la bienvenida a pantalla completa 3 s al abrir el lanzador. La animación Plymouth (logo escalado con latido) **no está probada en hardware real**. El menú de GRUB/syslinux del USB sigue con el aspecto por defecto.
- Probar solo la interfaz en tu PC: **Windows:** doble clic en `tools\test-windows.bat` (usa `tools/apps.windows.json`: YouTube/Netflix/Navegador abren en tu navegador). **Linux:** `./tools/test-launcher.sh`. En Windows, WiFi/Bluetooth/Sonido/Pantalla/Tienda no funcionan (son del sistema Linux).

## 10. Solución de problemas

| Síntoma | Qué hacer |
|---|---|
| No arranca desde USB | Prueba el otro modo (UEFI/Legacy), desactiva Secure Boot, regraba en modo DD, otro puerto USB 2.0 |
| Pantalla negra tras el logo | En el menú de arranque pulsa `e` y añade `nomodeset` al final de la línea del kernel; si funciona, tu GPU necesita otro driver |
| Se ve pero sin imagen en TV | Cambia de puerto HDMI/otro cable; en el tile Pantalla elige resolución 1080p; algunos TV necesitan encender antes que la PC |
| WiFi no aparece | `rfkill list` en consola (Ctrl+Alt+F2); tarjetas Broadcom/Realtek raras pueden requerir firmware extra: añádelo en `hydratv.list.chroot` y recompila; prueba un cable o un adaptador USB WiFi |
| Sin audio por HDMI | Tile Sonido → pestaña *Configuración* → perfil "Digital Stereo (HDMI)"; revisa que el TV no esté silenciado |
| Video entrecortado | Ve a YouTube TV en 720p/1080p; comprueba VAAPI con `vainfo`; en CPUs muy antiguas evita 4K |
| Kodi no abre | Puede fallar `--windowing=wayland`; edita `apps.json` y cambia el comando por `["kodi"]` (usa XWayland) |
| El tile dice "no esta instalado" | Falta el paquete; agrégalo en la lista y recompila |

## Seguridad y legalidad

- El demonio escucha solo en `127.0.0.1`, valida `Host`, exige una cabecera propia en POST y ejecuta únicamente comandos de la lista blanca `apps.json`.
- No hay contraseñas ni servicios abiertos a la red. El usuario `tv` no tiene SSH.
- Solo se usan paquetes de los repositorios oficiales de Debian (incluye firmware no libre de `non-free-firmware`). No se incluyen marcas ni binarios de Google. Respeta las condiciones de YouTube y de los servicios que uses.
