#!/bin/bash
# Prueba SOLO la interfaz del lanzador en tu PC (sin construir el SO).
# Abre http://127.0.0.1:8765/ en un navegador. Las apps de apps.json que no existan en tu PC responden "no esta instalado".
cd "$(dirname "$0")/../config/includes.chroot"
export HYDRATV_APPS="$PWD/etc/hydratv/apps.json" HYDRATV_THEME="$PWD/etc/hydratv/theme.json" \
       HYDRATV_THEME_DIR="$PWD/etc/hydratv/theme" HYDRATV_STORE="$PWD/etc/hydratv/store.json" HYDRATV_WEB="$PWD/usr/share/hydratv/launcher"
exec python3 usr/local/lib/hydratv/shelld.py
