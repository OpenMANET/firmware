# Examples from the 25.12 upgrade

These are the harnesses and analysis scripts the 24.10 to 25.12 upgrade used, copied
as they were on 2026-12-25. They are here because writing them again from nothing is
slow, and several of them (the two-sided handler and wireless-core tests) took days to
get right.

Read this before using one:

- **They are not maintained and were not re-run after copying.** Each has the paths of
  the session that wrote it (a work folder, the build tree, the 1.9 and 1.10 source
  exports, unpacked image roots) written into it or into an `env.sh` beside it. None
  runs as it is. Copy the one that fits into the session's work folder, read it, and
  change the paths.
- **They are tied to 24.10 and 25.12:** file names, board names, package versions and
  the functions they stub belong to those releases. The method carries over; the names
  do not.
- **They are evidence tools, not checks with a pass mark.** Most print a comparison
  that a person then reads. The scripts in `../scripts/` are the tested, general ones;
  prefer those where they cover the job.
- Test passwords and the `10.41.x.x` addresses in them are the firmware's own defaults
  and made-up test values.

## `audit/`: the from-nothing audit (plan step 32)

The owner asked for a full audit "with ZERO assumptions from previous work". It ran as
eleven independent reviews, one per area, each given the common brief and one scope
file, each working only from source exports at exact commits, unpacked images, build
outputs and tests it ran itself.

| Path | What it is |
| --- | --- |
| `audit/BRIEF-COMMON.md` | The brief every reviewer got: what counts as evidence, what may not be opened, how to report. A template for the review passes of verification.md section 8 |
| `audit/scope/*.md` | One scope per area: `buildsys`, `images`, `targets`, `syscore`, `wcore`, `morse-kernel`, `morse-user`, `luci`, `pkgfeed`, `upgrade`, `docclaims`. Each lists the questions that area had to answer |
| `audit/mksrc.sh` | Makes fresh source exports of every repository at exact commits, so reviewers read sources and not a working tree |
| `audit/tools/` | Unpack every image of both releases; device tree dump and diff |
| `audit/final/treediff.py`, `verify.sh` | Tree comparison of unpacked roots of two builds; the per-step "only the fix changed" check before `compare-builds.sh` existed |

By area:

| Folder | Question it answers | Scripts to start from |
| --- | --- | --- |
| `audit/buildsys/` | Did every file the old release changed get a fate? Do both releases' board patches apply to pristine trees? Package sets, versions and origins per image | `pathacct.py` and `pathtable.py` (plan-versus-done accounting, file by file), `mkbase.sh` and `applycheck.sh`, `pkgsets.py`, `vercmp.py`, `origins.py`, `overlap.py` (one package name from two feeds), `norlayout.py`, `wfcheck.py` (workflows) |
| `audit/images/scripts/` | What is in each image and what is missing: package inventory, services and their start order, commands that scripts call and that no package provides, ELF and kernel module checks, syntax of every shipped script | `inv.py`, `invdiff.py`, `pkgdiff.py`, `services.py`, `shcmds.py`, `kmod.py`, `kmoddiff.py`, `elfcheck.py`, `syntax.py`, `ucodecheck.py`, `bootdiff.py` |
| `audit/targets/` | Kernel configuration by area, device trees and boot files, modules and their dependency closure, sysupgrade compatibility checks | `kcfg/kdiff.py`, `kcfg/areas.py`, `dt/cmp-boot.sh`, `dt/symcheck.py`, `mods/cmpmods.py`, `mods/depclosure.py`, `upg/fwcheck.sh` |
| `audit/syscore/` | Base system files and first-boot configuration generation per board | `scripts/run-config-generate.sh`, `scripts/hashtree.py`, `scripts/classify.py`, `scripts/cmdcheck.py` |
| `audit/wcore/` | The mac80211 wireless scripts: the old shell implementation against the new ucode one, driven with generated option sets and compared by the hostapd and wpa_supplicant files they write | `h/gencases.py`, `h/runcase.sh`, `h/drive110.uc`, `h/cmp.sh`, `h/sweep.py`, `h/stubfuncs.sh`, `mksb.sh`; `patchcmp.py` and `hunkctx.py` for the patch series |
| `audit/morse-kernel/` | The Morse drivers and their patches: effective diff of a patch series per function, calibration file (BCF) comparison by section, module parameters, regulatory tables in the driver against the regulatory data | `apply-series.sh`, `apply-capture.sh`, `effcmp.py`, `hunkcheck.py`, `fncmp.sh`, `bcfcmp.py`, `bcfall.py`, `modinfo.py`, `params.py`, `drvreg.py` |
| `audit/morse-user/scripts/` | The HaLow handler (netifd-morse) on both releases, run against a host build of each release's own netifd, ubus and uci in a sandbox made from the unpacked image; first-boot and upgrade simulation of the wireless defaults; settings migration | `build-host-stack.sh`, `build-busybox.sh`, `mk-sandbox.sh`, `gen-scenarios.py`, `gen-opt-scenarios.py`, `cmp-all.py`, `cmp-validate.py`, `fb-run.sh`, `fb-upgrade.sh`, `mig-gen.py`, `mig-run.sh`, `confkeys.py` (every generated hostapd key has a parser branch) |
| `audit/lead/wd32/`, `audit/lead/br32/` | The wireless core under scenarios: disabled radio at boot, disable and enable, channel and mode changes, a radio that fails during setup, bridge membership; each run through the real netifd of one release with timing | `wd32/run-sc.sh`, `wd32/run-matrix.sh`, `wd32/cmp-matrix.sh`, `br32/timed-run.sh`, `br32/run-l08.sh` |
| `audit/luci/scripts/` | LuCI: menu entries and their targets, ACLs, ubus methods the pages call, options the pages write against options the scripts read, removed APIs | `menus.py`, `menucmp.py`, `aclcheck.py`, `ubusmeth.py`, `wopts.py`, `declopts.py`, `removedapi.py`, `carry.py` |
| `audit/pkgfeed/` | The packages feed: every recipe carried, dependency scan, and the package manager on the image's own repository lists and keys in a sandbox | `scripts/run-feed-tests.sh`, `scripts/key-test.sh`, `scripts/tagged-state-test.sh`, `scripts/extra-upgrade-test.sh`, `scripts/depscan.py`, `apktest/` |
| `audit/upgrade/` | Sysupgrade from the old release keeping settings, simulated: which files are kept, what the new release's first-boot scripts do with them | `mkkept.sh`, `run_sims.sh`, `keptdiff.sh` |
| `audit/review32/` | The follow-up reviews of the audit's own fixes (several rounds): bridge selection, EU channel migration, mesh, timing | `c5/model-bridge.uc`, `c10/run-eu.sh`, `lanes3/`, `lanes4/` |

## Earlier harnesses

| Folder | What it is |
| --- | --- |
| `first-boot/` | `mkroot.sh` builds a scratch root with a real `uci` for running first-boot and migration scripts; `t-*.sh` are the test cases (board Wi-Fi defaults, duplicate radio removal, EU channel migration, beacon interval migration); `harness.sh` simulates the boot script's `uci-defaults` pass for a board name. Give `uci` its own save folder (`-t`) or it writes into the host's |
| `handler-loader/` | The wireless handler loader of the image run with one and with two handler scripts (`run.uc`, `lib/utils.uc`, and the handler sets `h-*` and `v-*`). It reproduced the stock loader that never returned with two handlers |
| `luci-merge/` | Tools for merging the vendor's LuCI branch: `lostcheck.py` (changes lost in a three-way merge), `jscheck.py` (a structural JavaScript check for a machine without Node), `podiff.py`, `pomerge.py`, `poprov.py` and `poupcheck.py` (translation files), `resolve.py` |
| `package-manager/` | `apk-tag-test.sh` and `apk-trust-test.sh` (does the image's repository setup leave fork packages installable; which keys are trusted), `test_custom_feeds.sh` |
| `build/` | `vermagic-compare.sh` (kernel module magic against the official release, the reason published kernel modules can or cannot be installed), `check-workflows.py` (workflow files without a workflow linter), `arch-feed-gap.py` (packages the image wants that a published feed lacks, per architecture), `rootcmp.py` (an opkg-based 24.10 root against an apk-based 25.12 root), `cfgcmp.py`, `ikconfig.py` (kernel configuration out of a kernel image) |
