# OpenMANET 1.10: Migration from OpenWrt 24.10 to 25.12

**Status:** Draft 0. The interview is done; the research that leads to recommendations hasn't started.
**Date:** 2026-12-19
**Branches (local only, not pushed):**

| Repo | Branch | Base | Commit |
|---|---|---|---|
| OpenMANET/firmware | `1.10.0-dev` | `origin/1.9.0-dev` | `79f313d7` |
| OpenMANET/packages (`/home/corey/packages`) | `1.10.0-dev` | `origin/1.9.0-dev` | `e387cea` |
| OpenMANET/luci | not created yet | will be based on `openwrt/luci` `openwrt-25.12` | — |

---

## 1. Decisions (from the interview)

| Topic | Decision |
|---|---|
| Deliverable | Plan first. After approval, port and build. |
| Upstream base | OpenWrt tag `v25.12.7`. Feeds pinned to the commits in v25.12.7's `feeds.conf.default`. |
| Package manager | Move to **APK** (the upstream default). |
| APK signing key | Generate the production ECDSA key pair on openmanet-build. Never print the private key. The user loads it into GitHub secrets. |
| Version strings | `CONFIG_VERSION_NUMBER="25.12"`, `CONFIG_VERSION_CODE="1.10.0"`. Packages publish under `packages-repo/25.12/`. |
| Morse feed | Move the pin from `fc332b0` to `main`. |
| mac80211 (6.12.61 → 6.18.67) | Research first, then recommend. |
| Boards that must build | ekh-bcm2711, ekh-bcm2710, halowlink2, ht-hd01-v2, venice, raven |
| Sign-off for this phase | Every board builds cleanly with all configured packages. |
| Upgrade path | **Required:** a 1.9.x device can sysupgrade to 1.10 and keep its config, on every board. |
| Packages missing or broken in 25.12 | Use a replacement or a small patch, and report each change with evidence. |
| Commit structure | One commit importing stock v25.12.7, then one commit per OpenMANET customization area. |
| Disk | Allowed to delete `build_dir` and `staging_dir` in `/home/corey/firmware`; keep `dl/`. |
| Git | Everything stays local until review. Ask before any push or PR. |

---

## 2. Verified findings so far

Each finding lists how it was checked.

### 2.1 Where the fork sits relative to upstream

- The fork's git history has no upstream ancestry. The root commit `c55c88bc` ("Initial commit", 2025-12-12) is a squashed import, so moving to 25.12 can't be done with a normal git merge.
- The closest upstream tree is `openwrt-24.10` at **`aa8e6a95`** ("kernel: bump 6.6 to 6.6.138", 2026-05-11). 1.10.0-dev differs from it in 601 files (+24,577 / −34,785 lines).
  - *How:* tree diff of 1.10.0-dev against every `openwrt-24.10` commit since 2026-01-01; this one had the fewest changed files. For comparison: v24.10.5 differs in 837 files and v24.10.8 in 1,025.
  - Caveat: this is the closest match by tree diff, not proof of the exact commit the fork was taken from. Some of the 601 files are upstream changes the fork doesn't have (for example, airoha and rockchip patches), not OpenMANET changes. Separating the two is research item R1.
- The 1.9.0-dev base (and so 1.10.0-dev) is 7 commits and 43 files ahead of the 1.8.1 tag.

### 2.2 What changes upstream in v25.12.7

*Checked by reading the `v25.12.7` tree; the tag's commit date is 2026-12-19.*

| Item | 1.10.0-dev today | v25.12.7 | Where checked |
|---|---|---|---|
| Kernel (bcm27xx, ramips, imx) | 6.6.138 | 6.12 | `target/linux/{bcm27xx,ramips,imx}/Makefile` `KERNEL_PATCHVER` |
| mac80211 backports | 6.12.61 (+34 fork patches) | 6.18.67 | `package/kernel/mac80211/Makefile` `PKG_VERSION` |
| Package manager | OPKG (`USE_APK` depends on `BROKEN`) | APK, `USE_APK` default `y` | `config/Config-build.in` |
| Default feeds | packages, luci, routing, telephony | adds **video** | `feeds.conf.default` |

- The `openwrt-25.12` branch head (`28b2ec11`, "OpenWrt v25.12.7: revert to branch defaults") differs from the tag in only 5 files.
- In v25.12.7, OPKG can still be selected (`USE_APK` is a plain bool there). That path hasn't been build-tested, and APK is the chosen direction anyway.

### 2.3 Fork changes that need porting (vs `aa8e6a95`)

*From `git diff --name-status aa8e6a95 1.10.0-dev`, limited to the build system, packages and the three hardware platforms in use. These are file counts; checking each one is research item R2.*

| Area | Added or modified |
|---|---|
| `package/kernel/mac80211/patches` | 34 added |
| `package/kernel/mt76/patches` | 8 added |
| `package/network/services/hostapd` | 13 patches added, plus edits to the Makefile, Config.in, `hostapd.uc` and the ubus sources |
| `package/network/config/netifd` | 4 patches, plus edits to `init.d/network` |
| `package/network/config/wifi-scripts` | 5 files modified (`hostapd.sh`, `netifd-wireless.sh`, `mac80211.sh`, `mac80211.uc`, `wifi-detect.uc`) |
| `target/linux/bcm27xx` | 7 kernel patches, 9 `ekh01` distroconfig files, base-files, image Makefile, `cmdline.txt`, kernel configs |
| `target/linux/ramips` | DTS `mt7621_morse_halowlink2.dts`, `mt7628an_heltec_ht-hd01-v2.dts` (**not in upstream 25.12.7**), 3 kernel patches, image `.mk` files, mt7621 kernel config |
| `target/linux/imx` | cortexa53 image and board.d network edits |
| `target/linux/generic` | hack-6.6 and pending-6.6 edits |
| Kernel module packages | `pwm.mk` added; `i2c.mk`, `leds.mk`, `video.mk` modified |
| Other packages | `rpi-firmware-nonfree` added; uhttpd, iw and iwinfo patches |
| Build system | `include/feeds.mk`, `include/version.mk`, `rules.mk` (ccache compiler check), `scripts/feeds`, `scripts/ext-tools.sh`, `scripts/patch-kernel.sh` (check for reject files) |
| OpenMANET-only | `boards/`, `patches/<board>/`, `scripts/openmanet_setup.sh`, `.github/workflows/` |

### 2.4 Custom repo setup (needs a full rework for APK)

- **On the device** (OpenMANET/packages `1.9.0-dev`, `boards/bsp-common/files/`):
  - `uci-defaults/15_openmanet_custom_feeds` writes `/etc/opkg/customfeeds.conf` with `src/gz` lines pointing at
    `https://openmanet.github.io/packages-repo/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}/openmanet` and `.../targets/${DISTRIB_TARGET}/packages`.
  - `init.d/openmanet-opkg-key` installs the usign public key `/etc/opkg/keys/a0e0dd4a324a953d` on every boot.
- **In CI** (`.github/workflows/build-firmware.yml`, `build-release.yml`): package indexes are signed with usign (`USIGN_PRIVATE_KEY` / `USIGN_PUBLIC_KEY` secrets) and published to `OpenMANET/packages-repo` under the hard-coded path `24.10/`.
- **In the build system** (`include/feeds.mk`, `include/version.mk`): the fork adds a custom repo URL (`%p`, `CONFIG_VERSION_REPO_CUSTOM`, `CONFIG_FEEDS_WITH_CUSTOM_REPO`) to the **OPKG** feed generator only. No Kconfig option defines either setting anywhere in the tree, so this code can't currently be turned on.
- In v25.12.7, `include/feeds.mk` has a separate `FeedSourcesAppendAPK` that writes `.../packages.adb` URLs. The fork's custom-repo hook would have to be re-added there if it's kept.

### 2.5 Feed status

*From `git ls-remote --heads` on each repo, 2026-12-19.*

| Feed | Today on 1.10.0-dev | 25.12 availability |
|---|---|---|
| openmanet (OpenMANET/packages) | `;1.9.0-dev` (tracks the branch) | needs `1.10.0-dev` work (branch created locally) |
| morse (MorseMicro/morse-feed) | `^fc332b0` (2026-05-03) | only a `main` branch; `main` = `c6d0267` (2026-10-14), 116 commits ahead |
| gateworks | `^d1d23cd` | has a **`25.12`** branch |
| packages, routing, telephony | openwrt `24.10` commits | `openwrt-25.12` branches exist; the v25.12.7 pins come from its `feeds.conf.default` |
| luci (OpenMANET/luci fork) | `^53e6515` | only `24.10`, `24.10-mm-merge` and `main`; **no 25.12 branch** |
| video | not used | new upstream feed in 25.12 |

- Morse Micro's own OpenWrt tree (`MorseMicro/openwrt`) has no 25.12-based branch; the newest are `mm/v24.10.5` and `mm/v24.10.8`.

### 2.6 Morse drivers (corrects the README)

- The `1.10.0-dev` README says "Morse Micro Drivers 2.0.x". **That is out of date.**
- The HaLow drivers boards actually use come from the **OpenMANET feed**:
  - `morse-micro/mm6108-driver` → `kmod-mm6108` **2.2.2**
  - `morse-micro/mm8108-driver` → `kmod-mm8108` **2.2.3**
- `kmod-morse` is set to `=n` in the `ekh-bcm2710` and `venice` board configs. It's provided both by morse-feed's `morse_driver` (`MORSE_FEED_SOURCE_VERSION` 1.17.8 / mm8108-2.0.0 at `fc332b0`) and by OpenMANET's `drivers/morse_driver` (Gateworks fork, `1.16.4-gateworks`).
- morse-feed `main` is at mm6108-2.2.2 / mm8108-2.2.3, the same driver versions OpenMANET already packages. Moving the pin mainly changes the userspace packages taken from morse-feed.
- morse-feed's `morse_driver` builds against OpenWrt's `kmod-mac80211` (`DEPENDS ... +!MORSE_CUSTOM_MAC80211:kmod-mac80211`). OpenMANET's `drivers/morse_driver/Makefile` reads `MAC80211_VERSION` from `package/kernel/mac80211/Makefile`.

### 2.7 Build host (openmanet-build)

- 6 CPU cores, 23 GB RAM. The root filesystem is 124 GB with 41 GB free.
- `/home/corey/firmware` (branch `1.8.1-dev`): `build_dir` 54 GB, `staging_dir` 6.7 GB, `dl` 2.8 GB, `bin` 1.6 GB.
- Host tools: gcc 13.3.0, Python 3.12.3, Go 1.22.2.

---

## 3. Research still to do before recommending anything

| ID | Question | Method |
|---|---|---|
| R1 | Which of the 601 differing files are OpenMANET changes and which are upstream changes the fork lacks? | Compare against later `openwrt-24.10` commits; classify each file. |
| R2 | For each OpenMANET patch or edit (mac80211, mt76, hostapd, netifd, wifi-scripts, bcm27xx, ramips, imx, generic), is it already in 25.12.7, does it need porting to 6.12 / 6.18, or is it no longer needed? | Patch-by-patch comparison against the v25.12.7 tree; record the evidence for each. |
| R3 | Do the Morse 2.2.2/2.2.3 drivers (and morse-feed `main`) build against kernel 6.12 and mac80211 6.18.67? | Inspect the driver sources' kernel-version checks, then a test build. This decides the mac80211 recommendation. Because the morse feed is being bumped, also confirm that mm6108-driver's hard-coded `MORSE_MAKEDEFS` still has `CONFIG_MORSE_SPI=y`, and whether the Seeed WM1302 `gpio-line-names` patch (991-0005) needs rebasing. |
| R4 | Does APK accept the package versions used in the OpenMANET, morse and gateworks feeds (for example `1.16.4-gateworks`, `mm8108-2.0.0`)? | No version check was found in v25.12.7's `include/package*.mk`, so this needs a test build. |
| R5 | APK repo setup on the device: `/etc/apk/repositories.d/` config, `/etc/apk/keys/` key, replacing `15_openmanet_custom_feeds` and `openmanet-opkg-key`. | Read the 25.12 base-files and apk packaging; design the replacements. |
| R6 | APK signing key generation and the CI changes (index generation and signing, `packages-repo/25.12/` layout, secrets). | Read 25.12's key-build handling and apk index generation. |
| R7 | Sysupgrade from 1.9.x (OPKG, kernel 6.6) to 1.10 (APK, kernel 6.12) keeping config, on every board. | Read 25.12's sysupgrade and keep.d handling, upstream 25.12 upgrade notes, and the image formats per board. |
| R8 | Which packages selected in `boards/*_diffconfig` are missing, renamed or moved (for example to the `video` feed) in 25.12? | Resolve each selected symbol against the v25.12.7 feeds. |
| R9 | Rebuilding OpenMANET/luci on luci `openwrt-25.12` (commit `4574ce50` from v25.12.7). | Diff OpenMANET/luci against upstream luci 24.10 to get the change set to re-apply. |
| R10 | `patches/<board>/` feed and tree patches still needed in 25.12? On 1.10.0-dev: morse reset, collectd (HaLow buffer, librrd lock, atomic config publish), glib2 libelf, Broadcom HCI UART, videoparser, iperf3 3.19.1, golang GCC 15, wifi-scripts skip HaLow, venice HCIUART_BCM and TIS TPM. | Check each against the v25.12.7 tree and feed pins. |
| R11 | Gateworks `25.12` branch: which commit to pin, and do the venice packages still apply? | Inspect the branch. |
| R12 | CI workflows: APK publishing, 25.12 paths, raven (not currently in the release matrix). | Review `.github/workflows/`. |
