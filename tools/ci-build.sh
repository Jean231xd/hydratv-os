#!/bin/bash
# Se ejecuta DENTRO de un contenedor Debian trixie (lo usa GitHub Actions). No lo ejecutes en tu PC.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends live-build debootstrap squashfs-tools xorriso \
  grub-pc-bin grub-efi-amd64-bin mtools dosfstools syslinux syslinux-utils isolinux \
  ca-certificates git
cd /work
# Subir archivos por la web de GitHub pierde el permiso de ejecucion: se restaura aqui.
chmod -R +x build.sh auto tools config/hooks config/includes.chroot/usr/local
lb clean --purge || true
lb config
lb build
ls -lh ./*.iso
