#!/bin/bash
# Construye HYDRA TV OS (ISO hibrida BIOS+UEFI). Ejecutar en Debian/Ubuntu (o WSL2) como usuario normal con sudo.
# Uso: ./build.sh        (construye)   |   ./build.sh clean   (limpia)
set -euo pipefail
cd "$(dirname "$0")"
[ "$(uname -s)" = Linux ] || { echo "Necesitas Linux (Debian/Ubuntu o WSL2)."; exit 1; }
case "$PWD" in /mnt/*) echo "No construyas en /mnt/c (permisos rotos). Copia el proyecto a ~/ ."; exit 1;; esac
if [ "${1:-}" = clean ]; then sudo lb clean --purge || true; exit 0; fi
sudo apt-get update
sudo apt-get install -y live-build debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin mtools dosfstools syslinux syslinux-utils isolinux
# Logo/tema (genera PNG si faltan)

sudo lb clean --purge || true
sudo ./auto/config
sudo ./auto/build
ISO=$(ls -1 *.iso 2>/dev/null | head -n1 || true)
[ -n "$ISO" ] || { echo "No se genero ISO. Revisa build.log"; exit 1; }
sha256sum "$ISO" | tee "$ISO.sha256"
echo "Listo: $ISO"
