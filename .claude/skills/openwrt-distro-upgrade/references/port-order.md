# Port order

The order that worked for 24.10 to 25.12. Each step is one commit (or a few) with one
subject, so a reviewer can read it and a defect can be traced to it. Record each step as
a row in the plan's progress table when it is done: what was carried, what changed, what
was checked, the commit.

## Before the first commit

- Create the new branches: in the firmware repo and the packages feed from the old
  release branches; for LuCI on the vendor's (or upstream's) branch for the new base,
  onto which the fork's commits are re-applied (step 14). Note the branch points.
- Keep the old release's source tree checked out somewhere unchanged: it is the
  reference for every comparison.
- Create a build tree separate from the tree being edited, with its own download
  folder for the new release (old and new releases use different source archives), and
  mark it for `scripts/build-board.sh` (verification.md, section 2).
- Build the old release's reference images, every board, in another build tree of
  their own, if the research phase has not done it. Keep the outputs for the whole
  upgrade.
- Check out sources with `umask 022`. A tree checked out under umask 0002 leaks
  group-write bits into images, and git-protocol tarball hashes depend on the umask.
- Production keys first if the package manager or its signing changed.

## The sequence

| # | Step | What to check |
| --- | --- | --- |
| 1 | Keys (if signing changed) | Private key mode 600, never printed; public key and fingerprint recorded |
| 2 | Import the stock release tag as one commit | A commit on the new branch (whose parent is the old release's tip) with exactly the tag's tree plus the plan document. Check the tag object and commit against upstream's own server, then that every path has the tag's mode and blob: `git diff --stat <tag> HEAD` lists only the plan document. The commit drops the fork's files on purpose; the following commits put them back. Re-delete the files the fork deletes on purpose in the project-files commit |
| 3 | Project files: licence, README, banner, docs, test scripts | Byte-identical to the old release unless they name versions |
| 4 | mac80211 | Each carried patch applies exactly; the package compiles with no new warning |
| 5 | Wi-Fi drivers the fork patches (mt76) | Functions the patches edit still exist under the same name |
| 6 | hostapd | The whole patch series applies with no fuzz; hooks that moved (C to ucode) are ported, not dropped |
| 7 | wifi-scripts | Port the edits into the scripts the build installs. If upstream rewrote them in another language, port the logic there and compare generated configuration files against the old release (verification.md) |
| 8 | netifd, DHCP clients | Patches land in the right functions; any fork edit to core scripts is listed as a core edit |
| 9 | iw, uhttpd, rpcd and other small base packages | Include vendor patches the old release never carried but the feature needs |
| 10 | Kernel generic patches and configs | A patch that only adds a Kconfig prompt still needs the symbol to exist |
| 11 | Each target the boards use (bcm27xx, ramips, imx, rockchip) | Every file the old release changed under the target is carried or has a recorded reason; image recipes produce the same image names and metadata |
| 12 | Kernel module packages | Same package definitions at the same places; requested modules exist |
| 13 | Firmware packages the fork adds | Files the new kernel's drivers ask for by name |
| 14 | LuCI branch | Merge the vendor's branch for the new base, re-apply the fork's commits, compare changed files with both parents |
| 15 | Feeds file | The fork's feeds come first, in the old order, so its packages still replace same-named ones. Upstream feeds pinned to the release's commits |
| 16 | Boards, per-board patches, the setup script | The setup script applies every board's patches with zero offset, fuzz or leftovers; toolchain URLs it builds exist |
| 17 | CI workflows | The fork's CI restored on top of the import; a workflow checker run on the result |
| 18 | The packages feed (its own branch) | Every recipe of the old branch is in the new one; each package the boards use compiles in the new tree; versions valid for the package manager |
| 19 | Build every board (sign-off) | verification.md |

Then: compare with the old release, review, fix, rebuild (phases 5 and 6 of SKILL.md).

### Compiling before the boards exist (steps 4 to 15)

The board configurations and the setup script return only in step 16, and
`scripts/build-board.sh` needs them. Until then, work in the build tree by hand:

1. Check out the work commit there, update and install the feeds, and configure one
   target the boards use from stock: select the target, subtarget and a device in
   `.config`, add the packages under test, run `make defconfig`.
2. Build the toolchain and a stock image once (`make -j V=s`). Its log is the baseline
   for "no new warning": compare unique warning sets with `scripts/warnset.sh`, old log
   against new.
3. For each area, compile the package alone and read the patch output:
   `make package/<path>/{clean,compile} V=s`. A kernel patch is checked with
   `make target/linux/{clean,prepare} V=s`.
4. Repeat on a second target when the area is built differently there (a MIPS board
   beside the ARM ones, a different kernel configuration).

Uncommitted work can be tried this way; `build-board.sh` builds commits only. Once a
commit has been built by `build-board.sh` and its result recorded, it is not rewritten.

## Rules for each commit

- **One subject per commit.** If a later fix touches two packages, split it so each
  commit holds only its own package's files.
- **Bump `PKG_RELEASE`** whenever a package's contents change. A fork build with
  upstream's exact version and release cannot be told apart from upstream's by the
  package manager.
- **Refresh patches so they apply exactly.** Fuzz is never acceptable: the hunk's
  context did not match and it may sit in the wrong place. Regenerate the patch against
  the source as it is when the patch is applied (the earlier patches of the series
  applied), and compare the patched file before and after: it must be byte-identical.
  An offset with matching context is tolerable when a patch is kept byte-identical to
  the old release's or the vendor's for traceability, provided the build's check
  confirms where each hunk landed (`build-patch-warnings.txt`, verification.md
  section 3). Say in the plan which patches are left with offsets and why.
- **Never edit stock patches** to make the fork's apply. If a fork patch moves a stock
  patch's hunk, the stock patch then applies at an offset: leave it, and expect it in
  `build-patch-warnings.txt` with verdict `OK`.
- **Cherry-pick upstream fixes** from the development branch in upstream's order, with
  their author kept. In 25.12 co-author trailers were removed from them too, at the
  owner's request; ask before keeping one.
- **Never rewrite a commit that has been built.** A correction to a built commit's
  message goes into the next commit's message; a correction to its content is a new
  commit. Otherwise recorded build results point at commits that no longer exist.
- **Message check:** no attribution lines (`scripts/check-commits.sh`).

## Per-area notes from 25.12

- **wifi-scripts:** upstream had two implementations, shell and ucode, and the build
  selected ucode. Edits carried into the shell files applied cleanly and did nothing.
  Before porting any script edit, find out which file the image actually contains
  (unpack a stock image of the new release and look).
- **Boot order:** upstream moved first-boot configuration generation into preinit,
  before kernel modules load. USB network adapters and anything else that needs a module
  were then missing when board files ran. The fork restored the old order; check where
  board.d, `kmodloader` and `wifi config` run on the new release.
- **Wireless core:** behaviour on configuration change, disabled radios, setup timeouts,
  and serial versus parallel radio setup all changed. A handler written for the old
  core (netifd-morse) relied on the old behaviour. Read the core's source, not only its
  changelog.
- **Upstream bugs on the stable branch:** the release shipped a wireless handler loader
  that never returned with two handler scripts installed, which only a fork with a
  second handler hits. The fix existed on the development branch. When a core component
  hangs or misbehaves only in the fork's setup, search the development branch for a fix
  before writing one.
- **Build determinism:** a library with an "auto" feature (glib's sysprof and libelf
  support) built differently depending on what else had already been staged. Two builds
  of the same commit must produce the same files apart from the known per-build values;
  if they do not, find the undeclared dependency and pin the feature off or on.
- **Targets the fork does not build:** leave them stock, and say in the plan that the
  file-by-file accounting excludes them.
