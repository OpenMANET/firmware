#!/bin/bash
# usage: compare-builds.sh <old board outdir> <new board outdir> <workdir> <host bin dir> [<NOR firmware partition bytes>]
#
# Compares two builds of the same board, as written by build-board.sh, and
# explains the differences between their sysupgrade images. Use it after
# every rebuild:
#   - against the previous build of the new release, to prove that a change
#     touched only what it was meant to touch;
#   - against a reference build of the old release, to list everything the
#     upgrade changed on a device (then every listed difference needs a cause).
#
#   <old/new board outdir>  <outdir>/<board> of build-board.sh
#   <workdir>               images are unpacked to <workdir>/<image>/{old,new}/root.
#                           Those two directories are replaced on every run.
#   <host bin dir>          <build tree>/staging_dir/host/bin (unsquashfs4, fwtool)
#   <NOR partition bytes>   only for NOR-flash sysupgrade.bin images: the size of
#                           the DTS "firmware" partition, to report the erase
#                           blocks left for settings (rootfs_data)
#
# An old image is matched to a new one by file name; when the names differ
# only in the version they carry (openmanet-1.9.0-... and openmanet-1.10.0-...)
# they are matched too, and the old name is printed.
#
# For each image it prints the files whose content differs and that are NOT
# of a kind that differs in every build, then the mode, type and symlink
# changes, then the files on one side only. The kinds that differ in every
# build are checked, not assumed:
#   LuCI cache tokens  header files are equal once the ?v=<token> is masked
#   Go programs        all differing bytes are inside the two build-ID notes (goid.py)
#   libcamera          all differing bytes are inside the per-build RSA modulus
#                      (modchk.py); its .sign files are then counted with it,
#                      because they are signatures made with that key (they
#                      are not checked one by one)
#   apk database       lib/apk/db/installed is counted only when no package was
#                      added, removed or changed version, no record changed
#                      without a file change, and every recorded checksum
#                      change is a file this comparison lists (apkdb-diff.py)
#   apk scripts        lib/apk/db/scripts.tar.gz is counted only when every
#                      script in it has the same content (tarcmp.py)
#
# What it does not look at: factory images and other output files (only their
# names are compared), the packages in bin/packages that no image installs,
# file ownership (images are unpacked as a normal user, and the package
# database's owner lines are not compared), and anything that needs a running
# device.
#
# Exit status: 0 when every image of the new build was matched and unpacked,
# is byte-identical to the old one before its root file system (boot loader,
# partition table, boot partition; kernel and metadata for NOR images), has
# no changed file that needs a cause, no mode, type or link change, no file on
# one side only and no group- or world-writable file; 1 otherwise (always 1
# for an old-release comparison). Differences in the configuration, the
# feeds, the manifests, the warnings and the inexact patch hunks are printed
# and do NOT change the status: read them.
set -u
export LC_ALL=C
[ $# -ge 4 ] || { sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//' >&2; exit 2; }
P=$(realpath "$1") || exit 2; O=$(realpath "$2") || exit 2
mkdir -p "$3" || exit 2
WD=$(realpath "$3"); H=$(realpath "$4") || exit 2; part=${5:-}
HERE=$(cd "$(dirname "$0")" && pwd)
b=$(basename "$O")
status=0
echo "######## $b"
grep "build rc" "$O/steps.log" | tail -1
echo "setup-script patches (setup.log) with offset/fuzz/failure: $(wc -l < "$O/patch-warnings.txt"); leftover .orig/.rej: $(cat "$O/patch-leftovers-after-setup.txt" "$O/patch-leftovers-before.txt" | wc -l)"

# ---- patches applied during the build
pw() { if [ -f "$1/build-patch-warnings.txt" ]; then cat "$1/build-patch-warnings.txt"; else python3 -I "$HERE/patchcheck.py" "$1/build.log"; fi; }
pw "$P" > "$WD/$b.patches-old.txt"; pw "$O" > "$WD/$b.patches-new.txt"
echo "build patches (build.log), new: $(tail -1 "$WD/$b.patches-new.txt")"
grep -E '^(FUZZ|FAILED)|\| CHECK |not confirmed' "$WD/$b.patches-new.txt" | grep -v '^inexact hunks' | sed 's/^/  /' | head -40 | cut -c1-400
cut -d'|' -f1-3 "$WD/$b.patches-old.txt" | grep -v '^inexact hunks' | sort -u > "$WD/$b.patches-old.k"
cut -d'|' -f1-3 "$WD/$b.patches-new.txt" | grep -v '^inexact hunks' | sort -u > "$WD/$b.patches-new.k"
echo "  inexact hunks not in the old build: $(comm -13 "$WD/$b.patches-old.k" "$WD/$b.patches-new.k" | wc -l), no longer inexact: $(comm -23 "$WD/$b.patches-old.k" "$WD/$b.patches-new.k" | wc -l)"
comm -13 "$WD/$b.patches-old.k" "$WD/$b.patches-new.k" | sed 's/^/    new: /' | head -40 | cut -c1-240
comm -23 "$WD/$b.patches-old.k" "$WD/$b.patches-new.k" | sed 's/^/    gone: /' | head -20 | cut -c1-240

if cmp -s "$P/config" "$O/config"; then echo ".config same"; else echo ".config DIFFERS ($(diff "$P/config" "$O/config" | grep -c '^[<>]') lines):"; diff "$P/config" "$O/config" | grep '^[<>]' | head -30 | cut -c1-160; fi
if cmp -s "$P/kernel/config" "$O/kernel/config"; then echo "kernel config same"; else echo "kernel config DIFFERS ($(diff "$P/kernel/config" "$O/kernel/config" | grep -c '^[<>]') lines):"; diff "$P/kernel/config" "$O/kernel/config" | grep '^[<>]' | head -30 | cut -c1-160; fi
echo "feeds:"; diff "$P/feed-state.txt" "$O/feed-state.txt" | grep '^[<>]' | cut -c1-120
T=$(dirname "$(find "$O/bin/targets" -name profiles.json | head -1)"); TP=$(dirname "$(find "$P/bin/targets" -name profiles.json | head -1)")
echo "target dir: new ${T#"$O"/}, old ${TP#"$P"/}"
# every version in a name: openmanet-24.10-1.9.0-... and openmanet-25.12-1.10.0-... compare equal
vkey() { sed -E ':a; s/-[0-9]+(\.[0-9]+)+(-(rc|snapshot)[0-9A-Za-z.]*)?-/-VER-/; ta'; }
if diff <(ls "$TP" | vkey) <(ls "$T" | vkey) > /dev/null; then echo "same output file list (ignoring the version in names)"; else echo "OUTPUT FILE LIST DIFFERS:"; diff <(ls "$TP" | vkey) <(ls "$T" | vkey) | grep '^[<>]' | head -20; fi
for m in $(cd "$T" && ls *.manifest 2>/dev/null); do
	om=$(ls "$TP" | while read -r f; do [ "$(echo "$f" | vkey)" = "$(echo "$m" | vkey)" ] && echo "$f"; done | head -1)
	[ -n "$om" ] || { echo "manifest $m: no old manifest"; continue; }
	echo "manifest $m: $(diff "$TP/$om" "$T/$m" | grep -c '^[<>]') differing lines"
	diff "$TP/$om" "$T/$m" | grep '^[<>]' | head -40 | cut -c1-120
done
python3 -I "$HERE/profiles-diff.py" "$TP/profiles.json" "$T/profiles.json"
echo "version.buildinfo: old $(cat "$TP/version.buildinfo" 2>/dev/null) new $(cat "$T/version.buildinfo" 2>/dev/null)"
"$HERE/warnset.sh" "$P/build.log" "$O/build.log"

mask() { sed -E 's/\?v=[A-Za-z0-9._~-]+/?v=TOKEN/g' "$1" | md5sum | cut -d' ' -f1; }
pkgdb() { if [ -f "$1/lib/apk/db/installed" ]; then echo "$1/lib/apk/db/installed"; elif [ -f "$1/usr/lib/opkg/status" ]; then echo "$1/usr/lib/opkg/status"; fi; }

for img in $(find "$O/bin/targets" \( -name '*sysupgrade.img.gz' -o -name '*sysupgrade.bin' \) -printf '%f\n' | sort); do
	n=${img%%-squashfs*}; D=$WD/$n
	new=$(find "$O/bin/targets" -name "$img" | head -1); old=$(find "$P/bin/targets" -name "$img" | head -1)
	echo "==== $img"
	if [ -z "$old" ]; then
		k=$(echo "$img" | vkey)
		cand=$(find "$P/bin/targets" \( -name '*sysupgrade.img.gz' -o -name '*sysupgrade.bin' \) | while read -r f; do [ "$(basename "$f" | vkey)" = "$k" ] && echo "$f"; done)
		if [ -n "$cand" ] && [ "$(echo "$cand" | wc -l)" -eq 1 ]; then
			old=$cand; echo "  old image: $(basename "$old") (matched ignoring the version in the name)"
		else
			echo "  NO OLD IMAGE matches this name (new or renamed): not compared. Old images:"; find "$P/bin/targets" \( -name '*sysupgrade.img.gz' -o -name '*sysupgrade.bin' \) -printf '    %f\n'
			status=1; continue
		fi
	fi
	echo "  size old $(stat -c %s "$old") B, new $(stat -c %s "$new") B"
	mkdir -p "$D"; ex=0
	case $img in
	*.bin)
		for v in old new; do
			f=$old; [ $v = new ] && f=$new
			echo "  -- $v"
			"$HERE/nor-img-root.sh" "$f" "$D/$v" "$H/fwtool" "$H/unsquashfs4" "${part:-0}" > "$D/extract-$v.log" 2>&1 || ex=1
			sed 's/^/  /' "$D/extract-$v.log"
		done
		[ -n "$part" ] || echo "  (no partition size given: ignore the erase-block lines above)"
		if cmp -s "$D/old/img.kernel" "$D/new/img.kernel"; then echo "  kernel part identical"; else echo "  KERNEL PART DIFFERS"; status=1; fi
		diff <(python3 -I -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1])),indent=1,sort_keys=True))' "$D/old/meta.json") \
		     <(python3 -I -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1])),indent=1,sort_keys=True))' "$D/new/meta.json") > "$D/meta-diff.txt"
		echo "  sysupgrade metadata differences (lines): $(wc -l < "$D/meta-diff.txt")"; sed 's/^/    /' "$D/meta-diff.txt" | head -10
		[ -s "$D/meta-diff.txt" ] && status=1
		;;
	*)
		for v in old new; do
			f=$old; [ $v = new ] && f=$new
			"$HERE/img-root.sh" "$f" "$D/$v" "$H/unsquashfs4" > "$D/extract-$v.log" 2>&1 || ex=1
			sed 's/^/  /' "$D/extract-$v.log"
		done
		# boot loader, partition table and boot partition, byte for byte
		python3 -I "$HERE/prefix.py" "$old" "$new" > "$D/prefix.txt" 2>&1; sed 's/^/  /' "$D/prefix.txt"
		grep -q 'bytes before the root partition: identical' "$D/prefix.txt" || status=1
		;;
	esac
	if [ $ex -ne 0 ] || [ ! -d "$D/old/root" ] || [ ! -d "$D/new/root" ]; then echo "  EXTRACTION FAILED OR INCOMPLETE: root file systems not compared"; status=1; continue; fi
	A=$D/old/root; B=$D/new/root
	diff -rq --no-dereference "$A" "$B" > "$D/rootfs-diff.raw"
	sed -n "s|^Files $A/\(.*\) and $B/.* differ\$|\1|p" "$D/rootfs-diff.raw" | sort > "$D/changed.txt"
	grep '^Only in ' "$D/rootfs-diff.raw" | sed -e "s|$A|OLD|" -e "s|$B|NEW|" > "$D/only.txt"
	# type, mode and symlink target of every path that is in both images
	(cd "$A" && find . -mindepth 1 -printf '%P\t%y %m %l\n' | sort) > "$D/meta-old.txt"
	(cd "$B" && find . -mindepth 1 -printf '%P\t%y %m %l\n' | sort) > "$D/meta-new.txt"
	join -t "$(printf '\t')" "$D/meta-old.txt" "$D/meta-new.txt" | awk -F'\t' '$2 != $3 { print $1 ": " $2 " -> " $3 }' > "$D/meta-changes.txt"
	find "$B" -xdev \( -type f -o -type d \) -perm /022 -printf '%m %P\n' > "$D/writable.txt"
	echo "  files: content changed $(wc -l < "$D/changed.txt"), only in one image $(wc -l < "$D/only.txt")"

	# ---- check the build-varying kinds, collect what they explain
	: > "$D/explained.txt"
	while IFS= read -r f; do
		case $f in
		*/header.htm|*/header.ut|*/version.lua|*/version.uc)
			[ "$(mask "$A/$f")" = "$(mask "$B/$f")" ] && echo "$f" >> "$D/explained.txt" ;;
		esac
	done < "$D/changed.txt"
	python3 -I "$HERE/goid.py" "$A" "$B" > "$D/goid.txt"; echo "  Go programs: $(grep -c '^ok' "$D/goid.txt") ok, $(grep -c '^FAIL' "$D/goid.txt") FAIL"
	grep '^FAIL' "$D/goid.txt" | sed 's/^/    /'
	sed -n 's|^ok   go \(.*\): only the build-ID notes differ.*|\1|p' "$D/goid.txt" >> "$D/explained.txt"
	L=$(grep -E '^usr/lib/libcamera\.so\.[0-9.]+$' "$D/changed.txt" | head -1)
	if [ -n "$L" ]; then
		if python3 -I "$HERE/modchk.py" "$A/$L" "$B/$L" > "$D/modchk.txt" 2>&1 && grep -q 'outside the modulus: 0$' "$D/modchk.txt"; then
			echo "$L" >> "$D/explained.txt"; grep -E '^usr/lib/libcamera/.*\.sign$' "$D/changed.txt" >> "$D/explained.txt"
		fi
		sed 's/^/  /' "$D/modchk.txt" | cut -c1-200
	fi
	da=$(pkgdb "$A"); db=$(pkgdb "$B")
	echo "  packages:"
	if [ -n "$da" ] && [ -n "$db" ]; then
		if python3 -I "$HERE/apkdb-diff.py" "$da" "$db" "$D/changed.txt" > "$D/apkdb-diff.txt"; then
			grep -qxF lib/apk/db/installed "$D/changed.txt" && echo lib/apk/db/installed >> "$D/explained.txt"
		fi
		sed -n '1,/^version changes/p' "$D/apkdb-diff.txt" | sed 's/^/    /' | cut -c1-400
		sed -n '/^version changes/,/^==\|^(an opkg\|^SUMMARY/p' "$D/apkdb-diff.txt" | grep '^   ' | head -12 | sed 's/^/    /' | cut -c1-160
		grep -E 'NO FILE CHANGED|only the package file differs|NOT in the changed-file list' -B0 "$D/apkdb-diff.txt" | head -10 | sed 's/^/    /' | cut -c1-200
		echo "    $(tail -1 "$D/apkdb-diff.txt") (detail: $D/apkdb-diff.txt)"
	else
		echo "    NO PACKAGE DATABASE found in one of the images"
	fi
	if grep -qxF lib/apk/db/scripts.tar.gz "$D/changed.txt"; then
		if python3 -I "$HERE/tarcmp.py" "$A/lib/apk/db/scripts.tar.gz" "$B/lib/apk/db/scripts.tar.gz" > "$D/tarcmp.txt" 2>&1; then
			echo lib/apk/db/scripts.tar.gz >> "$D/explained.txt"
		fi
		echo "    install $(tail -1 "$D/tarcmp.txt")"; grep -v '^scripts:' "$D/tarcmp.txt" | head -10 | sed 's/^/      /' | cut -c1-160
	fi
	sort -u "$D/explained.txt" -o "$D/explained.txt"
	comm -23 "$D/changed.txt" "$D/explained.txt" > "$D/unexplained.txt"
	echo "  changed files of a kind that differs in every build (checked): $(wc -l < "$D/explained.txt")"
	echo "  CHANGED FILES THAT NEED A CAUSE: $(wc -l < "$D/unexplained.txt") (list: $D/unexplained.txt)"
	sed 's/^/    /' "$D/unexplained.txt" | head -60 | cut -c1-160
	echo "  TYPE, MODE OR LINK-TARGET CHANGES: $(wc -l < "$D/meta-changes.txt") (list: $D/meta-changes.txt)"
	sed 's/^/    /' "$D/meta-changes.txt" | head -30 | cut -c1-160
	[ -s "$D/only.txt" ] && { echo "  only in one image:"; sed 's/^/    /' "$D/only.txt" | head -40 | cut -c1-160; }
	echo "  group- or world-writable files and dirs in new: $(wc -l < "$D/writable.txt")"; head -10 "$D/writable.txt" | sed 's/^/    /'
	if [ -s "$D/unexplained.txt" ] || [ -s "$D/meta-changes.txt" ] || [ -s "$D/only.txt" ] || [ -s "$D/writable.txt" ]; then status=1; fi
done
exit $status
