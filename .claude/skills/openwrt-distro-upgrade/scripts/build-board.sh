#!/bin/bash
# usage: build-board.sh <build tree> <outdir> <firmware repo> <board>
#
# Builds one board the way .github/workflows/build-firmware.yml does
# (openmanet_setup.sh -i -b <board>, make download, make V=s), from the
# firmware repo's committed HEAD, and keeps everything a later check needs.
#
#   <build tree>     a git worktree or clone of the firmware repo that is used
#                    ONLY for building. Every run discards its uncommitted
#                    changes, checks it out detached at the firmware repo's
#                    HEAD, and resets and cleans every feed checked out in it.
#                    Mark the tree once, to confirm that this is intended:
#                      touch "$(git -C <build tree> rev-parse --absolute-git-dir)/openwrt-build-tree"
#                    Without the mark the script refuses to run. Use a separate
#                    build tree for the old release's reference build: host
#                    tools and toolchains of two releases must not mix.
#   <outdir>         results go to <outdir>/<board>/, which must not hold an
#                    earlier build: use a new <outdir> for every rebuild round,
#                    so that stale images are never compared as current
#   <firmware repo>  the repo whose HEAD is built. Commits only: uncommitted
#                    changes and untracked files there are reported and NOT
#                    built. For the old release's reference build, give a
#                    checkout of the old release branch here.
#
# Environment:
#   JOBS            parallel jobs (default: number of CPUs)
#   GITENV          optional file to source before git network commands, for
#                   example scripts/gitenv.sh (rewrites git@github.com: to
#                   https for this process only, as CI does, without touching
#                   the global git config)
#   PRE_SETUP_HOOK  optional executable run in the build tree after the reset
#                   and before the setup script, with the board as argument.
#                   For workarounds of the build machine only (a missing host
#                   header, for example). What it changes shows in
#                   tree-before.txt; changes to tracked files and under the
#                   directories this script cleans are discarded by the next
#                   run. The hook is a child process: it cannot set environment
#                   variables for the build. Export those around this script
#                   (in 25.12 an exported PYTHONPATH reached the boot loader's
#                   host build; C_INCLUDE_PATH did not, the build system
#                   unexports it). Never use either for something an image
#                   needs: CI does neither.
#
# Feeds: the script does not edit feeds.conf.default (it is a tracked file and
# is reset). To build commits that exist only in local feed repositories, put
# an untracked feeds.conf in the build tree, with file:// URLs and the same
# pins; scripts/feeds prefers it, and feed-state.txt records what was built.
#
# Host tools and the toolchain are kept between boards; the target's build and
# staging dirs are removed (make clean) before and after, so every board build
# is a clean target build and the disk does not fill up.
#
# Read tree-before.txt after a run: it lists what in the build tree differed
# from the commit before the setup script ran. It is empty unless the hook
# changed something or an untracked file sits outside the cleaned directories
# (the script warns). An untracked top-level "files" directory would go into
# every image, so it is cleaned too.
#
# Exit codes: 1 cannot enter the build tree, 2 usage, 7 outdir already holds a
# build, 8 the build tree is not marked, is the firmware repo itself, or the
# hook failed, 9 checkout failed, 10 setup failed, 11 download failed, 12 build
# failed (build dirs are kept for debugging), 13 the build succeeded but the
# patch check did not complete (build-patch-warnings.txt is not usable).
set -u
[ $# -eq 4 ] || { sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//' >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd)
T=$(realpath "$1") || exit 2
mkdir -p "$2" || exit 2
O=$(realpath "$2"); FW=$(realpath "$3") || exit 2; b=$4
JOBS=${JOBS:-$(nproc)}
[ -z "${GITENV:-}" ] || GITENV=$(realpath "$GITENV")
[ -z "${PRE_SETUP_HOOK:-}" ] || PRE_SETUP_HOOK=$(realpath "$PRE_SETUP_HOOK")
L="$O/$b"

tt=$(git -C "$T" rev-parse --show-toplevel 2>/dev/null) || { echo "$T is not a git work tree" >&2; exit 8; }
ft=$(git -C "$FW" rev-parse --show-toplevel 2>/dev/null) || { echo "$FW is not a git work tree" >&2; exit 8; }
[ "$tt" != "$ft" ] || { echo "the build tree and the firmware repo are the same tree ($tt): refusing, uncommitted work would be discarded" >&2; exit 8; }
mark="$(git -C "$T" rev-parse --absolute-git-dir)/openwrt-build-tree"
[ -e "$mark" ] || { echo "$T is not marked as a build tree. This script discards uncommitted changes there. If that is intended: touch \"$mark\"" >&2; exit 8; }
[ ! -e "$L/steps.log" ] || { echo "$L already holds a build: use a new outdir for each rebuild round" >&2; exit 7; }

mkdir -p "$L"
cd "$T" || exit 1
[ -n "${GITENV:-}" ] && . "$GITENV"
# Source trees checked out under umask 0002 leak group-write bits into images.
umask 022
log() { echo "$(date -u +%FT%TZ) $b: $*" | tee -a "$L/steps.log"; }

head=$(git -C "$FW" rev-parse HEAD) || exit 9
# a separate clone does not have the firmware repo's new commits yet
git cat-file -e "$head^{commit}" 2>/dev/null || git fetch -q "$FW" HEAD || exit 9
git checkout -q -- . && git clean -fdq -- package target boards patches scripts toolchain tools include config files
git checkout -q --detach "$head" || exit 9
[ -z "$(git -C "$FW" status --porcelain)" ] || log "WARNING: firmware repo has uncommitted changes or untracked files (not built): $(git -C "$FW" status --porcelain | wc -l) paths"
log "start, tree HEAD $(git rev-parse HEAD)"
# patch(1) backups are git-ignored, so git clean keeps them; remove them too
git ls-files -z -o -i --exclude-standard -- package target | grep -zE '\.(orig|rej)$' | xargs -0r rm -f --
for f in feeds/*/; do
	# a src-link feed is a symlink to a repository somebody edits: leave it alone
	[ -L "${f%/}" ] && { log "feed ${f%/} is a symlink (src-link): not reset"; continue; }
	[ -d "$f/.git" ] || continue
	git -C "$f" checkout -q -- . && git -C "$f" clean -fdq
	(cd "$f" && git ls-files -z -o -i --exclude-standard | grep -zE '\.(orig|rej)$' | xargs -0r rm -f --)
done
if [ -n "${PRE_SETUP_HOOK:-}" ]; then
	"$PRE_SETUP_HOOK" "$b" > "$L/pre-setup-hook.log" 2>&1 || { log "pre-setup hook failed"; exit 8; }
	log "pre-setup hook ran: $PRE_SETUP_HOOK (build machine only; see tree-before.txt)"
fi
git status --porcelain > "$L/tree-before.txt"
[ -s "$L/tree-before.txt" ] && log "WARNING: the build tree differs from the commit before setup in $(wc -l < "$L/tree-before.txt") paths (tree-before.txt)"
leftovers() { find package target feeds/*/ \( -name '*.orig' -o -name '*.rej' \) -not -path '*/.git/*' 2>/dev/null; }
leftovers > "$L/patch-leftovers-before.txt"

log "setup"
nice -n 10 ./scripts/openmanet_setup.sh -i -b "$b" > "$L/setup.log" 2>&1
rc=$?
log "setup rc=$rc"
cp .config "$L/config"
[ $rc -eq 0 ] || exit 10

for f in feeds/*/; do
	[ -d "$f/.git" ] || continue
	n=$(basename "$f")
	echo "$n $(git -C "$f" rev-parse HEAD)"
	git -C "$f" status --porcelain | sed "s|^|$n: |"
done > "$L/feed-state.txt" 2>&1
git status --porcelain > "$L/tree-after-setup.txt"
leftovers > "$L/patch-leftovers-after-setup.txt"
[ -s "$L/patch-leftovers-after-setup.txt" ] && log "WARNING: patch leftovers after setup: $(tr '\n' ' ' < "$L/patch-leftovers-after-setup.txt")"
# "applied" is not "applied exactly": offsets and fuzz are recorded as warnings.
# This file covers the per-board patches of the setup script only; the patches
# applied during the build are checked after it (build-patch-warnings.txt).
grep -E "offset|fuzz|FAILED|Reversed" "$L/setup.log" > "$L/patch-warnings.txt"
[ -s "$L/patch-warnings.txt" ] && log "WARNING: patch offset/fuzz/failure in setup.log"

target=$(sed -n 's/^CONFIG_TARGET_BOARD="\(.*\)"/\1/p' .config)
subtarget=$(sed -n 's/^CONFIG_TARGET_SUBTARGET="\(.*\)"/\1/p' .config)
arch=$(sed -n 's/^CONFIG_TARGET_ARCH_PACKAGES="\(.*\)"/\1/p' .config)
log "target $target/$subtarget arch $arch"

log "make clean"
make clean > "$L/clean.log" 2>&1
# Go's build cache survives make clean and can fill the disk over many builds
if [ -d tmp/go-build ]; then chmod -R u+w tmp/go-build 2>/dev/null; rm -rf "${T:?}/tmp/go-build"; fi

log "download"
nice -n 10 make download -j"$JOBS" > "$L/download.log" 2>&1
rc=$?
# make download returns 0 even when a package's download fails
grep -q "ERROR: package" "$L/download.log" && rc=1
log "download rc=$rc"
[ $rc -eq 0 ] || exit 11

log "build"
start=$(date +%s)
nice -n 10 make -j"$JOBS" V=s > "$L/build.log" 2>&1
rc=$?
log "build rc=$rc in $(( ($(date +%s) - start) / 60 )) min"

mkdir -p "$L/bin/targets" "$L/bin/packages"
cp -a "bin/targets/$target/$subtarget" "$L/bin/targets/" 2>/dev/null
cp -a "bin/packages/$arch" "$L/bin/packages/" 2>/dev/null
log "outputs copied; disk $(df -h --output=avail . | tail -1)"
# a failed build keeps its build dirs for debugging
[ $rc -eq 0 ] || exit 12

# Every patch hunk that applied with an offset or fuzz during the build, and
# where it landed. This needs the patched sources, so it runs before the clean.
python3 -I "$HERE/patchcheck.py" "$L/build.log" "$T" > "$L/build-patch-warnings.txt" 2>"$L/patchcheck.err"
pc=$?
# a complete run ends with the counts line and returns 0 or 1
if [ $pc -gt 1 ] || ! tail -1 "$L/build-patch-warnings.txt" | grep -q '^inexact hunks:'; then
	log "WARNING: the patch check did not complete (rc=$pc, see patchcheck.err): build-patch-warnings.txt is not usable"
	pc=13
else
	log "patches applied during the build: $(tail -1 "$L/build-patch-warnings.txt")"
	grep -v '^inexact hunks:' "$L/build-patch-warnings.txt" | grep -qE '^(FUZZ|FAILED)|\| CHECK |not confirmed' && log "WARNING: read build-patch-warnings.txt (fuzz, failure, or a hunk whose place needs reading)"
	pc=0
fi

# small build-tree files the post-build checks need: the kernel config,
# the DTBs and overlays, and the hostapd/wpa_supplicant build configs
bd=$(ls -d build_dir/target-"${arch}"_* 2>/dev/null | head -1)
kd=$(ls -d "$bd"/linux-"${target}"_"${subtarget}"/linux-* 2>/dev/null | head -1)
if [ -n "$kd" ]; then
	mkdir -p "$L/kernel"
	cp "$kd/.config" "$L/kernel/config"
	(cd "$kd" && find arch -name '*.dtb' -o -name '*.dtbo') > "$L/kernel/dtb-list.txt"
	# some targets build their DTBs outside the kernel tree; tar refuses an
	# empty archive, so copy only when there are some
	if [ -s "$L/kernel/dtb-list.txt" ]; then
		(cd "$kd" && tar -cf - $(cat "$L/kernel/dtb-list.txt")) | tar -C "$L/kernel" -xf -
	fi
fi
find "$bd" -maxdepth 4 -name .config \( -path '*hostapd*' -o -path '*wpa_supplicant*' -o -path '*wpad*' \) | while read -r f; do
	d="$L/wifi-configs/${f#"$bd"/}"; mkdir -p "$(dirname "$d")"; cp "$f" "$d"
done
log "build-tree files saved; make clean"
make clean > "$L/clean-after.log" 2>&1
log "done; disk $(df -h --output=avail . | tail -1)"
exit $pc
