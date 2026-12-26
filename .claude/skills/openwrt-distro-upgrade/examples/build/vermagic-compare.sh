#!/bin/sh
# Compute the kernel vermagic hash two boards' resolved .config files would give,
# the way include/kernel-defaults.mk (v25.12.7, Kernel/Configure/Default and
# Kernel/SetNoInitramfs, lines 104-130) computes it. Both boards must use the
# same target/subtarget (bcm27xx/bcm2711 here).
# Usage: vermagic-compare.sh <25.12 tree> <out dir> <board>=<config> <board>=<config>
set -eu
tree=$1; out=$2; shift 2
cd "$tree"
KL="target/linux/generic/config-6.12 target/linux/bcm27xx/config-6.12 target/linux/bcm27xx/bcm2711/config-6.12"
for arg in "$@"; do
  b=${arg%%=*}; cfg=${arg#*=}; d=$out/$b; mkdir -p "$d"
  ./scripts/kconfig.pl + + $KL > "$d/.config.target"
  awk '/^(#[[:space:]]+)?CONFIG_KERNEL/{sub("CONFIG_KERNEL_","CONFIG_");print}' "$cfg" >> "$d/.config.target"
  printf '%s\n' "# CONFIG_KALLSYMS_EXTRA_PASS is not set" "# CONFIG_KALLSYMS_ALL is not set" "CONFIG_KALLSYMS_UNCOMPRESSED=y" >> "$d/.config.target"
  ./scripts/package-metadata.pl kconfig tmp/.packageinfo "$cfg" 6.12 > "$d/.config.override"
  ./scripts/kconfig.pl 'm+' '+' "$d/.config.target" /dev/null "$d/.config.override" > "$d/.config.set"
  mv "$d/.config.set" "$d/.config.old"; grep -v INITRAMFS "$d/.config.old" > "$d/.config.set"
  printf '%s\n' 'CONFIG_INITRAMFS_SOURCE=""' '# CONFIG_INITRAMFS_FORCE is not set' '# CONFIG_INITRAMFS_PRESERVE_MTIME is not set' >> "$d/.config.set"
  grep '=[ym]' "$d/.config.set" | LC_ALL=C sort | md5sum | cut -d' ' -f1 > "$d/.vermagic"
  echo "$b vermagic=$(cat "$d/.vermagic")"
done
