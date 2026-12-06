#!/bin/bash
# Linux: graba la ISO en un USB. Uso: sudo ./tools/flash-usb.sh HYDRA TV.iso /dev/sdX
# ¡BORRA TODO el USB! Verifica el dispositivo con "lsblk" antes.
set -euo pipefail
ISO="${1:?ISO}"; DEV="${2:?/dev/sdX}"
[ "$(id -u)" = 0 ] || { echo "Ejecuta con sudo"; exit 1; }
[ -b "$DEV" ] || { echo "$DEV no es un dispositivo de bloque"; exit 1; }
[ "$(cat /sys/block/$(basename "$DEV")/removable 2>/dev/null)" = 1 ] || { echo "$DEV no parece un USB extraible. Abortando."; exit 1; }
lsblk "$DEV"; read -r -p "Se BORRARA $DEV. Escribe SI para continuar: " a; [ "$a" = SI ] || exit 1
umount "$DEV"?* 2>/dev/null || true
dd if="$ISO" of="$DEV" bs=4M status=progress conv=fsync && sync && echo "USB listo."
