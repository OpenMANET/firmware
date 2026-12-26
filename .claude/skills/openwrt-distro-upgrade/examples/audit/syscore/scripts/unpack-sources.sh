#!/bin/bash
# unpack-sources.sh [DESTDIR]  -> unpack the package sources cited in report.md and apply the patch series
# of each version (patch -p1). Reads tarballs from /home/corey/dl-25.12 and patches from $SRC. Writes only DESTDIR.
set -u
. "$(dirname "$0")/../env.sh"
D="${1:-$W/srcx}"; DL=/home/corey/dl-25.12
mkdir -p "$D"; cd "$D" || exit 1
unz() { [ -d "$D/$1" ] || tar --zstd -xf "$DL/$1.tar.zst" -C "$D"; }
patched() { # patched <unpacked dir> <new name> <patch dir> [patch files...]
	local src="$1" dst="$2" pdir="$3"; shift 3
	[ -d "$D/$dst" ] && return 0
	cp -r "$D/$src" "$D/$dst"
	local p; for p in "$@"; do (cd "$D/$dst" && patch -s -p1 < "$pdir/$p") || echo "PATCH FAILED: $dst $p"; done
}
for t in rpcd-2025.09.01~bba95191 rpcd-2026.10.04~d99f703e uhttpd-2025.07.06~7e64e8ba uhttpd-2026.11.05~93b05e0b \
	odhcp6c-2024.09.25~b6ae9ffa odhcp6c-2026.06.27~10a52220 procd-2026.03.14~c59f2d80 procd-2026.03.13~58eb263d \
	libiwinfo-2026.04.29~20baf99c libiwinfo-2026.12.16~fddb8642 firewall4-2024.12.18~18fc0ead firewall4-2025.03.17~b6e51575 \
	fstools-2024.07.14~408c2cc4 fstools-2026.05.23~16718b6e apk-3.0.5 opkg-2024.10.16~38eccbb1; do unz "$t"; done
for t in dropbear-2024.86 dropbear-2026.95; do [ -d "$D/$t" ] || tar -xjf "$DL/$t.tar.bz2" -C "$D"; done
P=$SRC/fw110/package/system/rpcd/patches
patched rpcd-2026.10.04~d99f703e rpcd-110-patched "$P" $(ls "$P")
P=$SRC/fw110/package/network/services/uhttpd/patches
patched uhttpd-2026.11.05~93b05e0b uhttpd-110-patched "$P" $(ls "$P")
P=$SRC/fw19/package/network/services/uhttpd/patches
patched uhttpd-2025.07.06~7e64e8ba uhttpd-19-patched "$P" $(ls "$P")
P=$SRC/fw110/package/system/procd/patches
patched procd-2026.03.13~58eb263d procd-110-patched "$P" $(ls "$P")
P=$SRC/pk110/utils/iwinfo/patches
patched libiwinfo-2026.12.16~fddb8642 iwinfo-110-patched "$P" $(ls "$P")
ls "$D"
