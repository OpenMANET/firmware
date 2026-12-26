# Project map

Where things are, as they stood at the end of the 25.12 upgrade (2026-12-25). Verify
each item against the repositories before relying on it: names and pins change.

## Repositories

| Repository | What it holds | Branches |
| --- | --- | --- |
| `OpenMANET/firmware` | The OpenWrt tree with the fork's changes, the board configurations, the setup script and CI | One development branch per OpenMANET release: `1.9.0-dev` (OpenWrt 24.10), `1.10.0-dev` (OpenWrt 25.12) |
| `OpenMANET/packages` | The fork's package feed: its own packages, the Morse Micro packages it maintains (`morse-micro/`), and packages it overrides | The branch `feeds.conf.default` names. For 1.10 that is `1.10.0-dev` |
| `OpenMANET/luci` | LuCI with Morse Micro's and the fork's changes | Pinned by commit in `feeds.conf.default`; 1.10 work was on a `25.12` branch that merges Morse Micro's LuCI branch for the release |
| `MorseMicro/morse-feed` | Morse Micro's own feed (board configuration files, regulatory data, some applications) | Pinned by commit |
| `Gateworks/gw-openwrt-packages` | Packages for the Gateworks Venice board | Pinned by commit |
| `openwrt/packages`, `routing`, `telephony`, `video` | Upstream feeds | Pinned to the commits the OpenWrt release tag names |

`feeds.conf.default` in the firmware repo is the single place that says which feed is
built at which commit. The fork's feed is listed first on purpose: a package it defines
replaces a same-named package of a later feed.

## In the firmware repo

| Path | What it is |
| --- | --- |
| `boards/<board>/target_diffconfig` (and `utils_`, `camera_`... files) | One folder per board that must build. `ls boards` minus `common` and `common_extras` is the board list: at the end of 25.12 `ekh-bcm2711`, `ekh-bcm2710`, `raven`, `venice`, `ht-hd01-v2`, `halowlink2`, `nanopi-r5c` |
| `boards/common/*_diffconfig` | Configuration every board gets (version strings, kernel modules, Morse, packages) |
| `boards/common_extras/` | Optional sets the setup script adds with `-x` |
| `patches/<board>/` | Per-board patches the setup script applies to the tree before a build |
| `scripts/openmanet_setup.sh` | `-i` updates and installs feeds, `-b <board>` assembles `.config` from the board's files and applies its patches. CI and `scripts/build-board.sh` of this skill both run `-i -b <board>` |
| `.github/workflows/build-firmware.yml` | The reusable build; `build-pr-<board>.yml` call it per board; `build-release.yml` builds and publishes a release |
| `docs/openwrt-<release>-migration.md` | The plan and record of an upgrade. `docs/openwrt-25.12-migration.md` is the worked example |

Image files are named `openmanet-<version>-<device>-<radio>-squashfs-sysupgrade.img.gz`
(disk images) or `.bin` (NOR flash boards). One board configuration can produce several
images (the Raspberry Pi 4 configuration builds SDIO, SPI and USB radio variants).

## Outside the repositories

- **Evidence and harnesses of the 25.12 work** were kept on the build machine in
  `openmanet-1.10-artifacts/` under the owner's home directory (ported patches, test
  scripts and their outputs, one folder per research item). If the folder still exists,
  read it before writing a harness again. A selection is bundled in this skill under
  `examples/`.
- **Reference build of the old release:** a full build of every board of the old
  release, in the `<outdir>/<board>/` layout of `scripts/build-board.sh`. It was made in
  a session work folder and may be gone; rebuild it if so (SKILL.md phase 1).
- **Project memory:** in 25.12 a memory service (Waypoint, reached through a connector)
  held the standing rules, an environment-and-paths note and one progress note per
  step. If no such service is connected, the plan document is the record: its status
  line, decisions table and progress table carry the same information, and the session's
  local memory folder holds the standing rules.
- **The plan's hosted copy:** in 25.12 the owner read the plan as a hosted document
  that was edited through a document connector, not in the repository (records.md).
  Ask the owner where they read the plan before assuming either.
- **Signing keys:** the package signing key lives outside the repositories on the build
  machine and in CI secrets. Its location is in project memory; never print it.

## The build environment

"The build environment" in the ground rules means the machine the session works on:
every board must build there, with the commands CI uses. CI itself can only be checked
by reading the workflows (and with a workflow checker) until the owner approves a push.
