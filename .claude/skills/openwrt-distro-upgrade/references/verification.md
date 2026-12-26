# Verification

What counts as evidence, how to build and check every board, how to compare with the
old release, and how to run reviews. The rule behind all of it: a statement in the plan
or in a report is backed by something that was run or read in this work, and the report
says which.

## Contents

1. What counts as evidence
2. Building every board
3. Checks on each build
4. Checks on each image
5. Comparing two builds
6. Comparing with the old release
7. Behaviour tests on the host
8. Review passes
9. Hardware tests
10. Sign-off

## 1. What counts as evidence

| Claim | Evidence that supports it | Not enough |
| --- | --- | --- |
| A patch is carried | It applies with no fuzz, any hunk at an offset is confirmed to sit where the patch meant (section 3), the package compiles, and the patched file is in the image | "It applies" |
| A feature works as before | The same inputs give the same outputs on old and new (generated files, command output, a host harness) | The changed lines are the same as before |
| A package is in the image | It is in the unpacked image's package database | It is in the board configuration or the device profile |
| A change touched nothing else | Old and new images differ only in the named files, plus verified per-build values | The diff of the commit is small |
| Upstream contains a patch | The upstream commit, found and read | The patch no longer applies |
| A file is the same as upstream's | Hash or byte comparison against the tag | It looks the same |
| Something works on a device | It ran on a device, with the output | It works in a harness (say "host test only") |

Subagent reports, web summaries and earlier sessions' notes are leads. Check them
against the source before they go into the plan as fact. When only a summary of a page
was read, say so.

## 2. Building every board

```sh
umask 022
# once per build tree: confirm that it may be reset on every run
touch "$(git -C <build tree> rev-parse --absolute-git-dir)/openwrt-build-tree"
export GITENV=<skill>/scripts/gitenv.sh        # optional; the URL rewrite CI uses
<skill>/scripts/build-board.sh <build tree> <outdir> <firmware repo> <board>
```

- **The build tree** is a worktree or clone of the firmware repo that is used only for
  building. The script discards uncommitted changes in it, checks out the firmware
  repo's HEAD detached (fetching it first if the tree is a clone), resets and cleans
  every feed checked out in it, runs `openmanet_setup.sh -i -b <board>`, `make clean`,
  `make download`, `make -j V=s`, copies logs and outputs to `<outdir>/<board>/`, checks
  the patches the build applied, and runs `make clean` again. It refuses a tree that is
  not marked, and the firmware repo itself.
- **Only commits are built.** Work that is not committed in the firmware repo,
  including a new file that was never added, is reported in `steps.log` and left out. To try an uncommitted change, compile the one package in the
  build tree by hand (port-order.md), then commit before the board builds.
- **A new `<outdir>` for every rebuild round.** The script refuses a board folder that
  already holds a build, so that an older image is never compared as the current one.
- **Local feeds.** `feeds.conf.default` is a tracked file and is reset on every run, so
  do not edit it in the build tree. When the packages or LuCI commits exist only in
  local repositories, put an untracked `feeds.conf` in the build tree: the same lines
  as `feeds.conf.default`, with `file:///path/to/repo` URLs and the same branch or
  commit pins. `scripts/feeds` prefers it. `feed-state.txt` in the output records the
  commit each feed was really built at: read it after every build. A release needs
  those commits to exist where `feeds.conf.default` points: a commit pin must name the
  built commit, and a feed pinned by branch (the fork's packages feed) needs that
  branch pushed with the built commit as its tip. Pushing needs the owner's approval,
  so until then this stays on the list of release blockers and CI cannot reproduce the
  build.
- **The old release's reference build** uses a build tree and download folder of its
  own, and a checkout of the old release branch as `<firmware repo>` (the unchanged
  old source tree that port-order.md asks for). `make clean` keeps host tools and
  toolchains, so building two releases in one tree mixes them. The 25.12 work built
  1.9 this way with the same script.
- Build boards one after another in the background. If the environment limits how long
  a job may run, give each job about three boards. Wait for a job to end before
  starting the next: they share the build tree.
- Do not commit to the firmware or packages branch while builds run, or boards are
  built at different commits.
- Disk: host tools and toolchains are kept between boards. Go's build cache survives
  `make clean`; the script removes it. Keep the download folder.
- **Build-machine workarounds.** A new target can need build-host packages the others
  never did (the Rockchip boot loader needs Python development headers and
  `pyelftools`). If they cannot be installed on the machine, unpack the distribution
  packages into a work folder and hand them to that one package's build: headers
  through the package's make flags, edited in the build tree by a `PRE_SETUP_HOOK`
  script, and Python modules through `PYTHONPATH` exported around `build-board.sh`
  (see the script's header; the hook cannot set environment variables). Change nothing
  in the repository for it, and add the packages to the CI and README lists.

## 3. Checks on each build

From `<outdir>/<board>/`:

- `steps.log`: `build rc=0`, and no `WARNING` line that has not been read.
- `tree-before.txt` empty: nothing in the build tree differed from the commit before
  the setup script ran (apart from what a pre-setup hook changed).
- `patch-warnings.txt` empty: no offset, fuzz, failure or reversed patch in the setup
  log (the per-board patches). `patch-leftovers-*.txt` empty: no `.orig` or `.rej` files.
- `build-patch-warnings.txt`: the patches the build itself applied (kernel, mac80211,
  hostapd, netifd, every package's `patches/`). These are applied with `patch -f`, which
  accepts offsets and fuzz without failing, and only `build.log` shows it. The last line
  starts with `inexact hunks:` and gives the counts; if it is missing the check did
  not complete (`patchcheck.err`, and the script returns 13). Read every line that is
  not `OFFSET ... | OK`:
  - `FUZZ`: context was ignored. Read the patched source, then refresh the patch so it
    applies exactly and prove the patched file is byte-identical to before.
  - `FAILED`, or a verdict "attribution not confirmed": find the message in
    `build.log` and resolve it.
  - `OFFSET ... | CHECK`: the hunk moved, and the script could not confirm on its own
    that it sits where the patch meant. Open the patched source at the line given and
    read it. The usual harmless causes: a later patch of the same series changed the
    same lines (the note then says where the hunk's first and last lines are), or
    upstream renamed or split the function (in 25.12 the kernel's `spi_setup` had
    become `__spi_setup`). Record each one in the plan, once, with the patch, the
    hunk, what was read and the cause; `compare-builds.sh` then shows only hunks that
    are new since the previous build. A CHECK hunk that was read and recorded does not
    block sign-off; one that was not read does.
  - `OFFSET ... | OK` is acceptable: the context matched exactly, the result is in the
    file once, the original form is nowhere else, and the enclosing line is the one
    the patch names. Where the note says "enclosing line not compared" (the patch's
    `@@` line names nothing: device trees, Makefiles) look once by eye; the count line
    says how many there are.
  - A note "given to this patch because its package has the result at the reported
    line" means two packages carry the same patch (the two Morse drivers do), so the
    log line fits both patch files; the script chose by position in the patched
    sources. "nearest the reported line, N lines away" is the same choice made less
    surely (a later patch of the series moved the lines): read it once. When
    `compare-builds.sh` has to read an old `build.log` without build folders, such a
    line goes to the most recently applied patch and can show up as "new" or "gone"
    under the twin patch's name: check the numbers in the message, not the name.

  In 25.12 a Morse patch (one file, carried in two packages) applied with
  fuzz 2 for two steps unnoticed, because only the setup log was being searched.
- `download.log`: no `ERROR: package` line (`make download` returns 0 regardless).
- `config`: compare with the previous build's. Every changed line has a reason.
- `kernel/config`: the same.
- `feed-state.txt`: each feed at the intended commit. The modified and untracked
  paths listed under a feed are the board's own patches, which the setup script
  applies to the feeds; the list must be exactly that set (compare with the previous
  build's file).
- `wifi-configs/`: the build configurations of hostapd, wpa_supplicant and the S1G
  variants, to compare with the old release's (pitfalls.md). `kernel/`: the kernel
  configuration and the compiled device trees and overlays, to compare and decompile.
- `bin/targets/.../profiles.json`: image names, supported devices, device packages.
- The manifest: package versions as expected.
- Compiler warnings: compare unique sets with `scripts/warnset.sh`, not counts.

## 4. Checks on each image

Unpack with `scripts/img-root.sh` (disk images) or `scripts/nor-img-root.sh` (NOR
sysupgrade images). `unsquashfs` returns 2 as a normal user because it cannot create
`/dev/console`; the scripts allow exactly that.

- **Boot:** the boot loader at its place, the partition layout, the kernel and device
  trees the board needs.
- **Kernel modules:** the vermagic of out-of-tree modules matches the kernel; the
  module load lines in `/etc/modules.d` carry the expected parameters.
- **Drivers the board needs are installed,** not only built: Ethernet, USB host,
  storage, the radio. Check the package database, then the file.
- **Morse:** driver, chip firmware and every calibration file each board type needs;
  `hostapd_s1g`, `wpa_supplicant_s1g`, `morse_cli`; the handler script; the regulatory
  data (morse-micro.md).
- **Programs are built for the board's architecture** (`file` on the fork's daemons).
- **Init order:** `/etc/rc.d` links of the fork's services, in the order they rely on.
- **First-boot scripts:** `/etc/board.d`, `/etc/uci-defaults`, `/lib/preinit`: the set
  the old release had, plus or minus recorded changes.
- **Permissions:** no group- or world-writable file or directory; `/etc/shadow`, SSH
  keys directory and `/root` as in the official image.
- **Sysupgrade metadata:** supported devices and compatibility version.
- **Flash space** on NOR boards: erase blocks left for settings and the distance to the
  next block boundary.
- **Each fix of the current step is in the image:** the changed file is byte-identical
  to the committed source.

## 5. Comparing two builds

```sh
<skill>/scripts/compare-builds.sh <old outdir>/<board> <new outdir>/<board> <workdir> \
    <build tree>/staging_dir/host/bin [<NOR firmware partition bytes>]
```

Run it after every rebuild against the previous build. It reports the patches the
build applied inexactly (and which of those are new), configuration and feed
differences, the manifest, unique compiler warnings, whether everything before the root
partition is byte-identical, and for each image:

- **Changed files that need a cause.** Files whose content differs and that are not of
  a kind that differs in every build. Those kinds are checked, not assumed: LuCI cache
  tokens, Go build-ID notes, the libcamera signing key, and the package database and
  install-script archive (counted only when no package was added, removed or changed
  version, no package record changed its metadata without a file change, and every
  install script has the same content). A record in which only the size of the `.apk`
  file changed is reported and allowed: a package that stores build-time file times
  (in 25.12, `luci-app-camera`) packs to a slightly different size each build with the
  same files inside; `apk adbdump` on the two `.apk` files shows only `mtime` and
  the package hash differ.
- **Type, mode or link-target changes.** A file that lost its execute bit or a symlink
  that points elsewhere has the same content and shows only here.
- **Files in one image only**, and group- or world-writable files (there must be none).

The exit status is 0 only when every image is the same as the old one apart from the
checked per-build values: same bytes before the root file system, no changed file that
needs a cause, no mode, type or link change, no file on one side only, no writable
file. Differences in the configuration, feeds, manifests, warnings and inexact patch
hunks are printed above the images and do not change the status, so read the whole
output. File ownership is not compared (images are unpacked as a normal user).

After a fix, the changed files are exactly the fix's files and the other lists are
empty. After a step that changed nothing a board builds (a documentation commit, a
board added for another target) all of them are empty and the script returns 0: in
25.12 the version strings in an image came from the configured version, not from the
firmware commit, so a new commit alone changed no file. If that ever changes, expect
`usr/lib/os-release` and `etc/openwrt_release` in the list and say why.

What the script does not look at: factory images and other output files (only their
names are compared), packages in `bin/packages` that no image installs, and anything
that needs a running device. NOR images are unpacked on the assumption of the ramips
layout (uImage kernel, squashfs, 64 KiB erase blocks) and disk images on the assumption
of an MBR whose partitions hold a squashfs root; a board with another layout needs its
own unpack step before its images can be compared.

For a changed binary, when it matters that only one function changed, disassemble both
with addresses masked and diff (this was done for `wpad` and `libiwinfo`).

## 6. Comparing with the old release

Use the old release's reference build (section 2): every board, from the release branch
tips, kept for the whole upgrade. Then:

- **File by file:** `compare-builds.sh <old release outdir>/<board> <new outdir>/<board>`.
  It matches images whose names differ only in the version they carry, and reads the
  old image's opkg package database where the new one has apk's. It always returns 1
  here; a "FAIL" line for a Go program and "a real difference" for libcamera only mean
  that they really changed. `<host bin dir>` is `staging_dir/host/bin` of any build
  tree that has completed a build (it holds `unsquashfs4` and `fwtool`); before the new
  release has one, use the old release's. For a NOR board give the size in bytes of
  the device tree's `firmware` partition as the last argument (in 25.12: 33226752 for
  ht-hd01-v2, 32899072 for halowlink2; read it from the board's device tree source). The list is long; work through it by package. For each package: version
  change with a reason, files added and removed with a reason. Read the mode and link
  changes as carefully as the content changes.
- **Package sets:** packages only in the old image need an explanation each (renamed,
  replaced, removed on purpose with the owner's decision, or a mistake).
- **Configuration files and defaults:** diff `/etc/config`, `/etc/board.d`,
  `/etc/uci-defaults`, `/lib/preinit`, `/etc/init.d` and `/etc/rc.d` listings, `/etc/sysctl.d`,
  hotplug scripts.
- **Kernel configuration:** diff old and new for every board; explain each symbol the
  fork's hardware uses.
- **Boot files:** the script says only whether the bytes before the root partition are
  identical, and between releases they never are. Mount or unpack the boot partition of
  both and compare `config.txt`, `cmdline.txt`, the device trees and overlays, and the
  boot script by hand.
- **Plan versus done, file by file:** for every file the old release changed relative
  to its upstream, state its fate in the new release: carried unchanged, carried with
  all of the old lines, ported, or dropped for a recorded reason. Count them. Do the
  same for every package recipe of the old packages branch.

Every difference ends up in one of four lists in the plan: intended change, upstream
change the owner accepted, pre-existing defect of the old release, defect fixed.

## 7. Behaviour tests on the host

Most defects of the 25.12 upgrade were reproduced without hardware by running the
image's own scripts on the build machine. Build these harnesses early and re-run them
on every image. The ones the 25.12 work used are in this skill's `examples/` folder,
as they were (see `examples/README.md`); start from them instead of from nothing.

- **Wireless configuration generation.** Run the old release's scripts and the new
  release's scripts on the same UCI options and diff the hostapd and wpa_supplicant
  files they write: access point, station, mesh, ad hoc; then a matrix of radio option
  sets across the phy types the boards have (several hundred sets were used). Feed
  unknown option names to the option parsers of both.
- **Wireless core scenarios.** Drive the new core through: a disabled radio at boot,
  disabling and enabling a running radio, a channel change, a mode change, a radio that
  goes down during setup, `wifi reconf` while a radio is up or being set up. Compare
  with what the old core did.
- **Handler loading.** Run the image's handler loader with every handler script the
  image installs (a stock loader hung with two).
- **First-boot scripts.** Run board.d and uci-defaults scripts for each board name in
  an isolated UCI directory and compare the resulting configuration with the old
  release's. Always give `uci` its own save directory (`-t`) in a harness, or it writes
  into the host's.
- **Settings migration.** Take settings as saved by the old release, run the new
  release's migration scripts, and check both hand-over paths.
- **Package manager.** With the image's repository lists and keys, against a local
  copy of the package indexes: update, list upgradable packages, install a fork package
  that depends on an upstream package, and an upgrade run.
- **Syntax:** every JSON, JavaScript, ucode and shell file the fork ships.
- **Repository tests:** the packages repository's own test scripts, on the patched
  sources.

State in the plan which tests are host tests. They show the logic; they do not show
timing, radio behaviour or anything a driver does.

## 8. Review passes

- Run several independent passes, each over one area, each told to work from the
  sources and the images and to give file and line evidence. Do not hand a reviewer the
  expected conclusion.
- Check every finding yourself before accepting it, and think through every code path
  before dismissing one.
- Review the fixes too, in rounds, until a round finds nothing. In 25.12 a fix was found
  wrong on the twelfth pass.
- Give each finding an ID, a class and a status, and keep the table in the plan.
- When the owner asks for a review "from the beginning", take nothing from earlier
  passes: re-derive.
- Compare against the official release as well: which upstream commits landed on the
  stable branch after the tag, and do any touch what the fork builds?

## 9. Hardware tests

Keep one numbered list in the plan, grouped by what they prove: boot and first-boot
addresses on every board; sysupgrade from the old release keeping settings; HaLow in
each mode and region the product supports; a mixed mesh of old and new nodes; the
second radio where a board has one; camera, GPS, Bluetooth where fitted; timing-related
items a host test cannot show (driver reload time, setup limits). Record who ran each
test, when and with which image. Until a test has run, the feature it covers is
"not tested on hardware", in those words.

## 10. Sign-off

The port is done when all of these hold, and the report says so item by item:

- Every board builds from a clean target build at the same commits. "No patch warning"
  means both files: `patch-warnings.txt` is empty, and `build-patch-warnings.txt` is
  complete, has no fuzz and no failure, and every `CHECK` or unconfirmed line in it has
  been read and recorded in the plan (section 3).
- `feed-state.txt` shows the commits the plan names. Whether `feeds.conf.default` can
  reach them (pushed branches, matching pins) is stated, as a release blocker if not.
- Every image passes the image checks, and differs from the previous build only as
  intended.
- Every difference from the old release has a cause in the plan.
- The plan-versus-done accounting has no file or recipe without a fate.
- The old release branches have no commit that the new branches lack.
- No commit carries an attribution line; nothing was pushed unless the owner asked.
- The plan, its hosted copy and project memory agree with the repository.
- Open items are listed as open: hardware tests, release blockers, questions waiting
  for the owner.
