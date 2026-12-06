#!/bin/bash
# Prueba la ISO en una maquina virtual (no toca tu disco). Uso: ./tools/test-qemu.sh HYDRA TV.iso
ISO="${1:?ISO}"
ACCEL=""; [ -w /dev/kvm ] && ACCEL="-enable-kvm -cpu host"
exec qemu-system-x86_64 $ACCEL -m 4096 -smp 2 -vga virtio -display gtk \
  -device intel-hda -device hda-duplex -nic user,model=virtio-net-pci \
  -cdrom "$ISO" -boot d
