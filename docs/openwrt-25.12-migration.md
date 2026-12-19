# OpenMANET 1.10: Migration from OpenWrt 24.10 to 25.12

**Status:** Draft 1. Research items R1, R2, R3, R4, R8 and R10 are done (section 4). R13 (Morse Micro) is done except for the hardware tests (4.10); the findings of its userspace build check are not yet folded into this plan. R5, R6, R7, R9, R11 and R12 are still open. The OpenMANET/packages fixes from 4.8 are approved and committed locally (section 1). On 2026-12-19 a working `iwinfo` command became a requirement: 4.10 now restores the C `iwinfo` with Morse's S1G support, built and tested in the 25.12 test tree, and `c57d48f` is needed for it. No other port work has started.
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
| OpenMANET/packages fixes (4.8) | Approved 2026-12-19. Committed on packages `1.10.0-dev`, local only: `b9699bf` adds `+rpcd` to openmanet-morse-stack and both themes; `c57d48f` adds `+iwinfo` to netifd-morse (empty on stock 25.12; with 4.10 M2 it puts the C `iwinfo` in every image, D-M2); `47aa727` changes luci-app-rangetest to `+uhttpd +uclient-fetch`. |
| aiohttp stack (4.8) | Package it in the OpenMANET feed: aiohttp, multidict, yarl, propcache and aiohappyeyeballs, plus aiosignal 1.4.0. Decided 2026-12-19. |
| morse-feed version fixes (4.6) | Carry them as patches applied to morse-feed. Decided 2026-12-19. |
| hostapd S1G/DPP series (4.2) | Port it to 25.12. Decided 2026-12-19. |
| mac80211 900-0022 and 900-0023 (4.2) | Explanation requested (4.9). Recommendation: drop. |
| Kernel modules that no longer exist (4.8) | Remove the requests in the port's board-config commit. Decided 2026-12-19. |
| docker on halowlink2 and ht-hd01-v2 (4.8) | Accept: no docker on the MIPS boards. Decided 2026-12-19. |
| Morse Micro | **Required:** all Morse Micro functionality must keep working, and every dependency between OpenMANET and Morse Micro must be understood (R13). |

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
| R4 | Does APK accept the package versions used in the OpenMANET, morse and gateworks feeds (for example `1.16.4-gateworks`, `mm8108-2.0.0`)? | The check isn't in `include/package*.mk`; it's in `apk mkpkg`. Test with the host apk built from v25.12.7 (done, 4.6). |
| R5 | APK repo setup on the device: `/etc/apk/repositories.d/` config, `/etc/apk/keys/` key, replacing `15_openmanet_custom_feeds` and `openmanet-opkg-key`. | Read the 25.12 base-files and apk packaging; design the replacements. |
| R6 | APK signing key generation and the CI changes (index generation and signing, `packages-repo/25.12/` layout, secrets). | Read 25.12's key-build handling and apk index generation. |
| R7 | Sysupgrade from 1.9.x (OPKG, kernel 6.6) to 1.10 (APK, kernel 6.12) keeping config, on every board. | Read 25.12's sysupgrade and keep.d handling, upstream 25.12 upgrade notes, and the image formats per board. |
| R8 | Which packages selected in `boards/*_diffconfig` are missing, renamed or moved (for example to the `video` feed) in 25.12? | Resolve each selected symbol against the v25.12.7 feeds. |
| R9 | Rebuilding OpenMANET/luci on luci `openwrt-25.12` (commit `4574ce50` from v25.12.7). | Diff OpenMANET/luci against upstream luci 24.10 to get the change set to re-apply. |
| R10 | `patches/<board>/` feed and tree patches still needed in 25.12? On 1.10.0-dev: morse reset, collectd (HaLow buffer, librrd lock, atomic config publish), glib2 libelf, Broadcom HCI UART, videoparser, iperf3 3.19.1, golang GCC 15, wifi-scripts skip HaLow, venice HCIUART_BCM and TIS TPM. | Check each against the v25.12.7 tree and feed pins. |
| R11 | Gateworks `25.12` branch: which commit to pin, and do the venice packages still apply? | Inspect the branch. |
| R12 | CI workflows: APK publishing, 25.12 paths, raven (not currently in the release matrix). | Review `.github/workflows/`. |
| R13 | Morse Micro end to end: every kernel, mac80211, driver, firmware, userspace and runtime dependency between OpenMANET and Morse Micro, and its status on 25.12. Gateworks' 25.12 Morse integration (GW16167 wiki page and the Gateworks `25.12` feed) as a reference. | Four reviews with file:line evidence: kernel side, userspace packages with 25.12 build tests, runtime integration, and userspace/driver version compatibility. Then one consolidated section. |

## 4. Research results

R1, R2, R3, R4, R8 and R10 are complete. R13 is complete apart from its userspace build check (4.10). R5, R6, R7, R9, R11 and R12 are still open. Every result below was checked against the v25.12.7 tree, a test application of the patch, or a test build, and the evidence is recorded with it.

### 4.1 R1: OpenMANET changes versus upstream drift

250 of the 601 files that differ between OpenWrt 24.10 (`aa8e6a95`) and `1.10.0-dev` are OpenMANET changes that must be carried to 25.12. The rest are upstream content, which 25.12.7 replaces. Each file was classified by checking whether later `openwrt-24.10` commits (shallow history from 2025-10-01, 446 commits) carry the same change.

| Class | Files | What happens in 25.12 |
| --- | --- | --- |
| OpenMANET changes on built boards | 250 (191 added, 59 modified) | Port each one (4.2 to 4.4) |
| Changes under targets OpenMANET doesn't build | 61, across 16 targets (airoha, apm821xx, armsr, ath79, bcm53xx, gemini, ipq40xx, lantiq, mediatek, mpc85xx, mvebu, qualcommax, realtek, rockchip, starfive, x86) | Take stock 25.12.7; spot checks showed upstream content, for example an mvebu patch by Imre Kaloz |
| Upstream drift (in later 24.10, missing from the fork) | 263 | Superseded by 25.12.7 |
| Upstream files deleted in the fork | 29 (4 `.github`/`.vscode` files, the rest patches for unbuilt targets) | Take stock 25.12.7; keep the 4 deletions |

Two unbuilt-target patches appear in two classes, so the classes sum to 603 entries for 601 files. Build-system files such as `rules.mk` and `scripts/ext-tools.sh` fall in upstream drift, so they need no port.

### 4.2 R2: wireless and network packages

Most OpenMANET wireless patches carry over. The real porting work is 6 mac80211 patches, the hostapd S1G/DPP series, and a few script and Makefile conflicts. Each patch was applied to the hash-checked 25.12.7 source, after 25.12.7's own patches, and classed as clean, fuzz, already present or conflict.

| Package (25.12.7 source) | OpenMANET changes | Result | Action |
| --- | --- | --- | --- |
| mac80211 (backports 6.18.67) | 35 patches | 15 already upstream: 900-0003 to 900-0019 (13 patches) are in torvalds v6.18 per GitHub compare, 904 is present, and 902-00001 (S1G_NO_PRIMARY) is present in 6.18.67 at include/uapi/linux/nl80211.h:4629 and net/wireless/nl80211.c:1389-1391. 14 apply: 900-0020, 900-0021, 901-0001/2/3, 903, 908, 999-0024, 999-0027 clean; mesh-congestion, 999-0008, 999-0009, assoc-timeout, enable_aggr_vo with fuzz. 6 conflict. | Drop 15, carry 14, port 6: 900-0022, 900-0023 (S1G RI; proposed for dropping instead, see 4.9), 999-0006, 999-0007, 999-0018, 999-0025. Two of the carried patches apply but need source fixes to compile: mesh-congestion and 999-0027 (4.5) |
| mt76 (`39c960c3`, 2026-03-19) | 10 patches + mt7915e install hook | 9 clean, 1 fuzz (0010) | Carry; the Makefile hook conflicts only on `PKG_RELEASE` (25.12.7 has 4) |
| hostapd (hostap `ca266cc2`, 2025-08-26) | 14 patches + 6 source/file edits | Clean: 620, 900-0008, 900-0009, 995. Fuzz: 900-0005, 994. Conflict: 621, 900-0001/2/3/4/6/7, 900-0010. Makefile (3 hunks) and `ap/ubus.h` (2) conflict. `wpa_supplicant/ubus.c/.h` no longer exist (25.12 uses `ucode.c/.h`) | 995 (SAE crash fix) is required. The S1G/DPP series is dormant: `DRIVER_11AH_SUPPORT` and `DPP_SUPPORT` are unset in every board config and feed. Port or drop is an open decision |
| wifi-scripts | 5 file edits | Clean: `netifd-wireless.sh`, `wireless/mac80211.sh`, `wifi-detect.uc`. Conflict: `hostapd.sh` (3 hunks), `mac80211.uc` (2) | Re-apply 2 by hand; add the 4.10 M2 edit (don't install the ucode `iwinfo`) |
| netifd (`cbb83a18`) | 4 patches + `init.d/network` | All apply | Carry |
| iw (6.17) | `300-event-formatting` | Clean | Carry |
| iwinfo (`fddb8642`) | Fork builds MorseMicro/iwinfo `20baf99c` (ABI 20250326) | Makefile (2 hunks) and `100-multi_radio.patch` (5) conflict | Carry as an openmanet feed override: 25.12's source plus one merged Morse patch, C CLI always installed (4.10 M2 and M4, built and tested). The morse feed has no iwinfo, so `feeds install -f -p morse iwinfo` in `openmanet_setup.sh` does nothing; point it at the openmanet feed |
| uhttpd (`93b05e0b`) | custom-headers patch + config/init | Config and init clean; patch conflicts (2 hunks); upstream has only json_script add-header | Port the patch |

All of these are core OpenWrt packages. OpenMANET's standing preference is to override them from the openmanet feed rather than patch the firmware tree; whether to move them there is an open decision.

### 4.3 R2: kernel patches on 6.12.122

Every OpenMANET kernel patch has a working 6.12 form: 8 carry over, 1 is replaced by Morse Micro's own 6.12 version, and 1 is dropped because 6.12 already has the driver. The test rebuilt OpenWrt's patch order from `include/quilt.mk` on linux-6.12.122 (SHA-256 checked): generic files, backport-6.12, pending-6.12, hack-6.12, then platform files and patches-6.12. Stock 25.12.7 alone applies with 0 failures. With the proposed OpenMANET set in exact build order, all patches apply with 0 failures: generic, bcm27xx 890, ramips 50, imx 11.

| Patch | Result on 6.12.122 | Action |
| --- | --- | --- |
| bcm27xx 991-0001 sdio, 991-0003 spi, 991-0004 raven overlays | Clean | Carry |
| bcm27xx 991-0005 HAT gpio-line-names (WM1302) | Clean | Carry; no rebase needed |
| bcm27xx 991-dt-overlays-build-morse-overlays | Clean | Carry |
| bcm27xx 992-0001 board_name/model into userspace | Fuzz 1 | Carry; refresh with quilt |
| bcm27xx 991-0007 SPI CS pin on init | Conflict: 6.12 moved the code into `spi_toggle_csgpiod()` with `chip_select[0]` | Replace with MorseMicro/rpi-linux commit `000a77f50668` (branch `mm/rpi-6.12.21/mm6108-2.2.x`; same `spi.c` on mm8108-2.2.x), same author and date as the 6.6 patch; applies at `-F0` with line offsets only |
| ramips 831 mtk-mmc non-removable SDIO | Clean | Carry |
| ramips 851 leds-pwm-multicolor default intensity | Clean | Carry |
| ramips 850 GPIO PWM driver | Conflict: a 6.6 backport of upstream `7f61257cd6e1` (v6.11), native in 6.12 with the same `pwm-gpio` compatible and `PWM_GPIO` symbol | Drop |
| generic pending 981 devcoredump selectable | Clean, applied in order before hack 904 | Carry as pending-6.12 |
| generic hack 904 debloat_dma_buf (OpenMANET removes the `heaps/Makefile` section for the Pi camera stack) | 25.12.7's section is byte-identical, so the same edit applies | Carry the edit |

The Morse driver guards its use of the 991-0007 flag with `#ifdef SPI_CONTROLLER_ENABLE_CS_GPIOD` and only emits a `#warning` when it is missing. Without the patch the SPI builds would compile but lose chip-select sequencing, so the replacement is required.

### 4.4 R2: kernel configs, kmods, device trees and image recipes

The board-level changes port with four real fixes: the Pi camera module must follow a driver rename, and three OpenMANET kmods duplicate packages 25.12.7 now ships. Each symbol was looked up in the patched 6.12 trees' Kconfig files, and each file delta was applied to its 25.12.7 version.

| Area | Finding | Action |
| --- | --- | --- |
| Pi camera unicam driver | In 6.12 the downstream driver is `CONFIG_VIDEO_BCM2835_UNICAM_LEGACY` (`bcm2835-unicam-legacy.ko`), which binds `brcm,bcm2835-unicam`, the compatible used by `bcm283x.dtsi` and 18 overlays. `CONFIG_VIDEO_BCM2835_UNICAM` is now the mainline driver, which binds only `brcm,bcm2835-unicam-upstream`. Same driver code, same `unicam` model name | Point kmod-camera-bcm2835-unicam at the legacy symbol, file and module name |
| `kmod-i2c-mux-pinctrl` (OpenMANET `i2c.mk`) | 25.12.7 defines it with the same module and priority; its `@PINCTRL_SUPPORT @USES_DEVICETREE` are met on bcm2710/bcm2711 | Drop OpenMANET's copy |
| `kmod-pwm-gpio` (OpenMANET `pwm.mk`) | 25.12.7's `kmod-gpio-pwm` ships the same `pwm-gpio.ko`; nothing selects OpenMANET's package | Drop `pwm.mk` |
| Other OpenMANET kmods | leds-pwm-multicolor, video-cci, video-dw9807-vcm, sensors imx477/imx219/ov5647/imx708: none exist in 25.12.7; all symbols and sources exist in 6.12. `generic video.mk` conflicts only on moved context | Carry |
| Kernel config deltas | All carry, except: `VIDEO_ST_VGXY61` is renamed `VIDEO_VGXY61`; `PWM_SYSFS` is gone (part of PWM core). The eight `PSTORE_*_COMPRESS` lines were already absent in 6.6.138, so they are dead today | Write as config-6.12; drop dead lines |
| ramips device trees | halowlink2 and HT-HD01-V2 compile on 25.12.7's dtsi. Their warnings (`mm6108_sdio@0` reg format) are identical on 24.10. Upstream adds always-on USB regulators (mt7621) and a PCIe perst pinctrl (mt7628) | No change |
| Pi overlays | mm610x-spi, mm810x-spi, mm_wlan, raven and sysinfo compile on 6.12; all 14 overlays named in the ekh01 distroconfig files exist | No change |
| Image recipes | All referenced kmods, image steps, `Device/rpi-3`/`rpi-4` and firmware blobs exist. Gateworks venice is byte-identical to 24.10. The mt7621 and mt76x8 additions apply (one with fuzz) | Carry |
| halowlink2 image size | The 1.8.0 sysupgrade image is 32,375,608 bytes against a 32128k limit, about 511 KiB of headroom | Measure in the build phase |
| Small conflicts | bcm27xx `Makefile` CI filter, `version.mk`, banner, mac80211 and mt76 `PKG_RELEASE`: context only | Re-apply by hand |
| `rpi-firmware-nonfree` | No 25.12.7 package installs the same files; source commit still reachable | Carry |

`include/version.mk`'s `VERSION_REPO_CUSTOM` and the `%p` token have no Kconfig symbol and only feed the OPKG feed list, so they are dormant. They don't carry over to APK unless R5 finds a use.

### 4.5 R3: kernel 6.12, mac80211 6.18.67 and the Morse drivers

**Recommendation: take mac80211 6.18.67, the 25.12.7 default.** Kernel 6.12.122, mac80211 6.18.67, `kmod-mm6108` 2.2.2 and `kmod-mm8108` 2.2.3 all build for bcm2711 once four OpenMANET source files are fixed. The test was a real build in a v25.12.7 tree with the R2 port and the ekh-bcm2711 configuration.

Evidence from the build:

- It produced `kmod-mac80211-6.12.122.6.18.67-r1.apk`, `kmod-mm6108-6.12.122.2.2.2-r6.apk` and `kmod-mm8108-6.12.122.2.2.3-r6.apk`.
- The Morse drivers compiled with `CONFIG_BACKPORT_VERSION=v6.18.67` against the mac80211 backport headers, and modpost reported no unresolved symbols.
- `morse.ko` has `depends=mac80211,cfg80211,crc7` and `vermagic=6.12.122`, and `apk adbdump` shows `kmod-mm6108` installs it.
- mm6108-driver's `MORSE_MAKEDEFS` still sets `CONFIG_MORSE_SPI=y`. The WM1302 patch 991-0005 applies clean (4.3).

| Build failure | Cause | Fix, confirmed by the rebuild |
| --- | --- | --- |
| Kernel `syncconfig` stops at a prompt for `VIDEO_GC0308` | OpenMANET sets `VIDEO_CAMERA_SENSOR=y`, and 6.12 adds sensor drivers the 6.6 config never mentions | Port the fork's camera kmods in `video.mk` and add `# CONFIG_VIDEO_{GC0308,GC05A2,GC08A3,GC2145,IMX283,MT9M114} is not set` to bcm27xx `config-6.12`. `make listnewconfig` then reports no new symbols on bcm2711 or bcm2710 |
| mac80211 `rx.c`: `RX_DROP_MONITOR` undeclared | `900-mac80211-restore-mesh-congestion-check.patch` uses a drop reason that 6.18 removed | Port the patch: add `RX_DROP_U_MESH_FWD_QUEUE_STOPPED` to `drop.h` and return it when the forwarding queue is stopped |
| mac80211: `-Werror=missing-prototypes` for `ieee80211_mpath_dump` and `hwmp_is_mpath_optimal` | 6.12's `scripts/Makefile.extrawarn` adds `-Wmissing-prototypes` to every build (6.6 did only with `W=1`), and bcm27xx sets `CONFIG_WERROR=y`, which adds `-Werror` | In `999-0027-halow_mesh_optimizations.patch`, make both functions `static`, and mark `ieee80211_mpath_dump` `__maybe_unused` because its callers exist only with `CONFIG_MAC80211_MHWMP_DEBUG` |
| mm6108 and mm8108: `-Werror=missing-prototypes` for `morse_get_active_ap` | Added by OpenMANET's `010-openmanet-spi-integration.patch` (mm6108) and `017-apsta-channel-switch.patch` (mm8108); the Morse Makefiles add `-Wall -Werror` | Make the helper `static` in both patches. A build of mm6108 with `-Wno-error` showed this was its only warning |

Still to do at port time: the same `listnewconfig` check and a full build for bcm2710, ramips mt7621 and mt76x8, and imx cortexa53.

### 4.6 R4: APK version strings

APK rejects several versions that OPKG accepted, in the OpenMANET feed and in morse-feed `main`. Every one has a numeric form that passes. The check lives in `apk mkpkg` (apk-tools 3.0.5 in v25.12.7), not in `include/package*.mk`.

*How:* `apk mkpkg` from the host apk that v25.12.7 builds, plus a validator compiled from apk-tools 3.0.5's own `version.c`, run on the computed `Version:` of every installed OpenMANET, Morse and Gateworks package in a 25.12 `tmp/.packageinfo`. Draft 0 assumed no check existed, and the first scan read literal `PKG_VERSION` lines, which missed computed versions such as morse-regdb's. Both are corrected here.

- `apk mkpkg` refuses `main-r22`, `mm8108-2.0.0-r8`, `v0.1.0-r0`, `v_0_7-r4` and `<kernel>.1.16.4-gateworks-r1` with "package version is invalid" (exit code 99). It accepts `1.4.0-r22`, `2.0.0-r8`, `0.1.0-r0`, `0.7-r4` and `2026.04.01~abcdef12-r1`.

| Feed | Package (current version) | Selected on boards | Numeric form (validator: OK) |
| --- | --- | --- | --- |
| openmanet | openmanetd (`main`) | all 6 | `PKG_SOURCE_DATE` plus a commit hash. With `PKG_VERSION` unset, `include/download.mk` builds `<date>~<hash>` itself |
| openmanet | morsecli, hostapd_s1g, wpa_supplicant_s1g, libwpa_client_s1g, smart_manager (`mm8108-2.0.0`) | all 6 | `2.0.0`, tag kept in `PKG_SOURCE_VERSION` |
| openmanet | libcamera, libcamera-utils (`v0.1.0`) | bcm27xx boards | `0.1.0` |
| openmanet | camera-onvif-server (`v_0_7`) | bcm27xx boards | `0.7` |
| openmanet | kmod-morse (`1.16.4-gateworks`) | none (`=n` where set) | `1.16.4` |
| morse | morse-regdb (`v2.15.0`, from `PKG_VERSION:=$(PKG_SOURCE_VERSION)`) | all 6 | `2.15.0` |
| morse | morse-board-config, morse-board-config-hotplug-model (`mm8108-2.2.3`, from `include/morse_version.mk`) | all 6 | `2.2.3` (`2.2.2` for the mm6108 variant) |
| morse | morse-dppd, morse-fw (`mm8108-2.2.3`), morse-wavemon (`0~0.9.5-4`), mt7603e-txpat-apx (`v1.1`), -artini and -halowlink2 (`v1.0`) | none | Fix if they're ever selected |

- MorseMicro has no branch with APK-valid versions. `main` (`c6d0267`) and `3.3-dev` (`main` plus 7 commits) use the same forms, so OpenMANET has to carry the morse fixes, either as patches applied to the feed or as overrides in the OpenMANET feed. That choice is open.
- Where a package uses the default source name (`PKG_SOURCE_SUBDIR ?= $(PKG_NAME)-$(PKG_VERSION)` in `include/download.mk`), changing `PKG_VERSION` changes the tarball, so its `PKG_MIRROR_HASH` must be regenerated.
- These look invalid in `.packageinfo` but aren't errors, because the build fills them in: kmods (`<LINUX_VERSION>-r`), toolchain libraries (`<LIBC_VERSION>`) and LuCI packages (`x`). luci.mk's `findrev` yields `yy.jjj.sssss~hash` inside git or `0.yymmdd.sssss` outside it; both pass. No OpenMANET LuCI package sets its own `PKG_VERSION`.

### 4.7 R10: per-board patches

Three of the per-board patches can go, because 25.12 already contains them. The rest carry, three with small retargets. Each was applied to the v25.12.7 tree or the pinned feed with `patch -N -p1`, as `openmanet_setup.sh` does.

| Patch (boards) | Result on 25.12 | Action |
| --- | --- | --- |
| 0001 add_videoparser_plugin_bad (ekh-bcm2711, raven) | gst1-plugins-bad 1.26.4 already builds `videoparsersbad` with `codecparsers` (Makefile lines 156 and 434) | Drop |
| 0003 iperf3 3.19.1 (ekh-bcm2711, raven) | The packages feed ships iperf3 3.22 | Drop |
| 0005 golang GCC 15 host fix (ekh-bcm2711, raven) | `golang-bootstrap/Makefile` line 282 already builds go1.4 with `-std=gnu17` | Drop |
| 0002 / 004 collectd HaLow buffer, 0010 librrd lock, 0011 atomic config publish | 25.12 ships collectd 5.12.3 with `PKG_RELEASE` 1. Patches 951 and 952 and the init hunk apply; only the `PKG_RELEASE` hunks fail | Carry; regenerate `PKG_RELEASE` as 1 → 2 |
| 0007 Broadcom HCI UART (bcm27xx boards), venice 0001 HCIUART_BCM | 25.12 splits `kmod-bluetooth`: `kmod-hci-uart` and `kmod-btusb` are now separate packages in `bluetooth.mk`. The retargeted patch applies, its Kconfig symbols exist in 6.12.122, and no other kmod ships `btbcm.ko` | Retarget to `KernelPackage/hci-uart`. Add `kmod-hci-uart` and `kmod-btusb` to kitchensink |
| 0001 bcm27xx-disable-generic-morse-reset (morse-bundle) | morse-feed `main` moved the context line from `morse.sh` to `morse-hostname.sh` (`7f8c515`). `chipreset.sh` still unbinds the first `mmc_host` it finds | Retarget the context line; it then applies to `main` |
| 0001 wifi-scripts skip Morse HaLow (halowlink2, ht-hd01-v2) | After OpenMANET's core `mac80211.uc` edit is ported (`bands_order` is now `["60G","6G","5G","2G","S1G"]`), the board patch still applies, at offset 6. It adds a second Morse skip (`DRIVER=morse` in `uevent`) next to the core edit's driver-path skip | Carry the core edit. The board patch is redundant; recommend dropping it |
| 0006 glib2 disable implicit libelf; venice 0003 TIS TPM | Clean | Carry |

### 4.8 R8: packages and options each board loses

Once 2 dependency bugs and 1 missing CLI are fixed, the 25.12 package set matches 24.10 except for items with a known cause and action, listed below.

*How:* real `make defconfig` for all six boards in a v25.12.7 tree with the 25.12 feed pins, morse-feed `main`, Gateworks `25.12` and OpenMANET `1.10.0-dev`, assembled the way CI does it. The result was compared with the same run on 1.10.0-dev (24.10).

Two caveats about the method:

- **Device profiles:** all nine OpenMANET device profiles are fork additions missing from stock 25.12.7, including the ekh `bcm2711_mm6108-*` and `bcm2710_mm6108-*` profiles. Without them a board selects no device and loses its device packages, so the fork's image recipes were ported first (4.4).
- **Scan bug:** a bug in the scan script skipped package names that contain hyphens. It was fixed and every comparison rerun.

**1. A Kconfig dependency loop drops three Morse UI packages on every board.**
- **Symptom:** `luci-lib-morseui`, `luci-app-ekhwizards` and `luci-theme-openmanetargon` end up unset, although `openmanet-morse-stack=y` selects them.
- **Cause:** morse-feed `main` changed morse-mode to `DEPENDS:=+netifd-morse +morse-regdb +rpcd-mod-ucode` (`fc332b0` had no `+rpcd-mod-ucode`).
  - rpcd plugins depend on `rpcd` without a `+`, so `scripts/package-metadata.pl` gives morse-mode, and every package that selects it, `depends on PACKAGE_rpcd`.
  - That closes a loop through `luci-base → rpcd-mod-luci → rpcd`.
  - kconfig marks a symbol valid before computing it (`scripts/config/symbol.c`, line 321), so inside the loop it reads stale values and the three packages come out unset.
  - The 24.10 runs report no recursive-dependency errors.
- **Fix (verified on all six boards):** add `+rpcd` to OpenMANET's `luci-theme-morseargon`, `luci-theme-openmanetargon` and `openmanet-morse-stack`. That turns the inherited `depends on` into `select` (package-metadata.pl keeps a `select` over a later `depends on`), and it matches what morse-feed's own `luci-theme-morseargon` already does (`+morse-mode +rpcd`).
- **Result of the fix:**
  - The three packages return on every board.
  - ekh-bcm2711 and ekh-bcm2710, the two boards that enable Japanese (`boards/common_extras/languages_diffconfig`), also regain `luci-i18n-morseui-ja`, as on 24.10. ekh-bcm2710, halowlink2, ht-hd01-v2 and venice regain the Lua LuCI runtime the theme needs.
  - The same package set comes from patching morse-mode itself, but this way touches only OpenMANET/packages.
- **Second, latent loop:** OpenMANET's `luci-app-rangetest` sits in a loop through `iptasn`, `mwan3` and `wget-ssl`. No board enables it, so images are unaffected, but `CONFIG_PACKAGE_luci-app-rangetest=y` won't stick on 25.12. Changing its `uhttpd uclient-fetch` dependencies to `+uhttpd +uclient-fetch` removes the loop (verified).
- The six loops that remain are upstream self-references in packages no board uses: dnsdist, dnsdist-full, snort3, knot-resolver, openappid and luci-app-weechat.

**2. The `iwinfo` command changes; 1.10 puts the C command back (revised 2026-12-19).**
- **What changed:** 24.10's `kmod-cfg80211` pulled in the C `iwinfo` package unconditionally. 25.12 does so only when `!WIFI_SCRIPTS_UCODE` (`package/kernel/mac80211/Makefile`, line 104). `WIFI_SCRIPTS_UCODE` defaults to `y` (`wifi-scripts/Config.in`) and is `y` on every board. With it set, the `iwinfo` package installs nothing (`package/network/utils/iwinfo/Makefile`, lines 114-117), and `/usr/bin/iwinfo` is a ucode script shipped by wifi-scripts (`files-ucode/usr/bin/iwinfo`).
- **Who is affected:** the ucode script accepts only `<dev> info|scan|txpowerlist|freqlist|assoclist|countrylist|htmodelist`, `phy`, `iface` and `nl80211 phyname <uci-section>`.
  - `nl80211 path`, `nl80211 phyname path=…` and `dot11ah phyname path=…` print nothing. netifd-morse, meshvisualizer, bsp-bcm271x's `94_openmanet_setup_wifi` and morse-bundle's `mm_dumps.sh` use them (line numbers in 4.10, "iwinfo on 25.12"). Morse's own feed (`main`) makes the same calls.
  - `iwinfo` with no arguments and `<dev> info` fail on the Morse interface (4.10 M3). openmanetd's status page and ht-service use those.
- **Requirement (2026-12-19):** "iwinfo must work for all scripts and openmanetd that relies on it."
- **Fix:** 4.10 M2 and M4. The C command and Morse's S1G library, built from 25.12's iwinfo source, replace the ucode script. They were built and tested in the 25.12 tree (4.10, "iwinfo on 25.12").
- **`c57d48f`:** it makes `iwinfo=y` on every board.
  - On stock 25.12 that package is empty, so on its own it does nothing. The earlier claim here, that it restored the command, was wrong.
  - With M2 the package holds the C command again, and `c57d48f` is what puts it in every image. Without it `iwinfo` stays `m`, because 25.12's `kmod-cfg80211` no longer selects it. Keep it (D-M2).

**Fixes 1 and 2 are committed** (approved 2026-12-19) on OpenMANET/packages `1.10.0-dev`, local only: `b9699bf`, `c57d48f` and `47aa727`.
- *Check:* six-board `make defconfig` with the packages branch before (`e387cea`) and after (`47aa727`), each after deleting the test tree's `tmp/` so every Makefile is rescanned.
- *Result on every board:* Kconfig loops 7 → 6 (the rpcd loop is gone); `iwinfo` m → y (empty on stock 25.12; it holds the C command with 4.10 M2); `luci-lib-morseui`, `luci-app-ekhwizards` and `luci-theme-openmanetargon` n → y.
- *Also:* on ekh-bcm2710, halowlink2, ht-hd01-v2 and venice, `luci-lua-runtime`, `luci-lib-base`, `luci-lib-ip`, `luci-lib-jsonc`, `luci-lib-nixio`, `liblucihttp-lua` and `libubus-lua` n → y and `ucode-mod-lua` m → y. `luci-i18n-morseui-ja` becomes y on the two ekh boards. Nothing else changes.
- *rangetest:* with `CONFIG_PACKAGE_luci-app-rangetest=y` added to ekh-bcm2711, it stays `y`, selects uhttpd and uclient-fetch, and no loop through iptasn is reported.

**3. Requested items lost only on 25.12.**

| Item (boards) | Cause, checked in the 6.12.122 source or the 25.12 tree | Action |
| --- | --- | --- |
| `kmod-camera-bcm2835-unicam`, `kmod-video-imx219/imx477/imx708/ov5647` (bcm27xx) | Fork kmods not yet in the test tree; `kmod-video-fwnode` is now `HIDDEN` and comes in through the sensors | Port as in 4.4 |
| `kmod-fs-ntfs` (all) | `fs/ntfs` is gone; `fs/ntfs3` remains and `kmod-fs-ntfs3` is already `=m` | Remove the request |
| `kmod-fs-fscache` (all) | `fs/fscache` is gone; `FSCACHE` is a bool under `fs/netfs`, and `kmod-fs-netfs` is `=m` | Remove the request |
| `kmod-hwmon-max6642` (all) | `max6642.c` is gone; MAX6642 is supported by lm90, and `kmod-hwmon-lm90` is `=m` | Remove the request |
| `kmod-sched-act-ipt` (all) | `net/sched/act_ipt.c` is gone; no replacement | Remove the request |
| `kmod-spi-ks8995` (all) | The driver moved to `drivers/net/dsa/ks8995.c`; 25.12 packages it as `kmod-dsa-ks8995` | Rename the request |
| `kmod-ledtrig-audio` (kitchensink) | No `LEDS_TRIGGER_AUDIO` in 6.12.122 | Remove the request |
| `kmod-usb-serial-xr_usb_serial_common` (all) | Not in the 25.12 packages feed | Remove, or port if anyone uses an XR21 adapter |
| `kmod-wdt-sp805` (all) | 25.12 restricts it to `@TARGET_armsr` (the ARM server/virtual-machine watchdog) | Remove the request |
| `kmod-hwmon-pwmfan` (halowlink2, ht-hd01-v2) | 25.12 adds `@PWM_SUPPORT`, which ramips doesn't declare in either release; nothing in OpenMANET uses pwm-fan | Remove the request |
| `luci-app-opkg` (all) | Replaced by APK and `luci-app-package-manager` | Remove the request (R5) |
| `luci-lib-docker` (bcm27xx, venice) | Removed; 25.12's `luci-app-dockerman` no longer uses it | Remove the request |
| `docker` (halowlink2, ht-hd01-v2) | docker 29.6.1 filters `mips*` out of its architectures; 24.10's 27.3.1 allowed them | Accept: no docker on the MIPS boards |
| `ZRAM_DEF_COMP_LZORLE` (venice) | Renamed `KERNEL_ZRAM_DEF_COMP_LZORLE`; already the default | Rename the line |
| `libmbedtls=n` (all) | APK uses mbedtls (`apk-mbedtls`) | Expected |

`kmod-asn1-encoder` also drops out, harmlessly: `kmod-tpm` no longer depends on it. `brcmfmac-firmware-43430b0-sdio` comes from the fork's `rpi-firmware-nonfree`, already marked Carry (4.4).

**4. The Python aiohttp stack needs repackaging.**
- **What's missing:** 25.12 ships Python 3.13.18 (24.10: 3.11.14). openwrt/packages commit `6b370bd511` ("treewide: remove Home Assistant dependencies", 2025-12-30) removed python-aiohttp 3.9.3, multidict and yarl.
- **Who needs it:** only `adsbtocot`, which is `=m` in `boards/common/openmanet_diffconfig` and so is a repository package, not part of any image. adsbcot 9.0.1 imports aiohttp at the top of `classes.py`. pytak 7.6.1 lists aiohttp only as an optional extra and imports it lazily.
- **Build test:** the 24.10 recipes don't build on 25.12.
  - They first need `PKG_BUILD_DEPENDS:=python-setuptools/host`, because Python 3.12 and later stopped bundling setuptools.
  - Even then, multidict 6.0.4's C extension fails against 3.13: `_PyArg_ParseStackAndKeywords`, `Py_TRASHCAN_SAFE_BEGIN` and `Py_TRASHCAN_SAFE_END` are gone.
- **What a current stack takes:**
  - 5 new packages: aiohttp 3.14.5, multidict 7.3.0, yarl 1.25.1, propcache 0.5.4 and aiohappyeyeballs 2.7.1. PyPI shows CPython 3.13 wheels for the first four; aiohappyeyeballs is pure Python.
  - 1 upgrade: aiosignal to 1.4.0 (25.12 has 1.3.1).
- **Decision needed:** package that stack in the OpenMANET feed and build-test it, or set `adsbtocot=n` for 1.10 and drop pytak's hard `+python3-aiohttp`.
- `python3-cgi`, `python3-cgitb` and `python3-distutils` are gone from the 3.12/3.13 standard library; no OpenMANET package uses them.

### 4.9 Why 900-0022 and 900-0023 are proposed for dropping

**Recommendation: drop both.** They add a kernel interface that nothing in the Morse stack calls, and porting them as written would break the nl80211 interface on 25.12.

**What they are.** Morse Micro (Ria Thomas) posted them to linux-wireless on 2025-12-09 as `[PATCH wireless-next v2 1/3]` and `2/3`.
- **0022** (cfg80211) adds the nl80211 command `NL80211_CMD_SET_S1G_RI` with the attribute `NL80211_ATTR_S1G_RI_FRAME_TYPE`. A program can use it to choose the Response Indication: the immediate response (Block Ack, NDP or none) that an S1G station announces after sending certain frames.
- **0023** (mac80211) stores that choice and passes it to the driver as `BSS_CHANGED_S1G_RI`. It also adds `IEEE80211_S1G_RI_{NO,NDP,NORMAL,LONG}_RESPONSE`, following IEEE 802.11-2024 Table 10-7.

**Nothing uses them.**
- *Search:* `S1G_RI`, `s1g_ri` and `BSS_CHANGED_S1G_RI` across:
  - the Morse drivers: mm6108 2.2.2, mm8108 2.2.3, and MorseMicro `morse_driver` `main` (mm6108-2.3.0, 2026-12-15);
  - Morse userspace: MorseMicro `hostap` `mm8108-2.0.0` (hostapd_s1g and wpa_supplicant_s1g) and `main`, `morse_cli` `mm8108-2.0.0` and `main`, and `smart_manager` `mm8108-2.0.0`;
  - the feeds: morse-feed `main`, OpenMANET/packages and the Gateworks `25.12` feed;
  - the fork's own core edits outside these two patches.
- *Result:* zero matches. The same search does find identifiers the drivers really use, such as `IEEE80211_CHAN_IGNORE` and `WLAN_ACTION_NDP_*`.
- The driver names response indication only in `s1g_radiotap.h`, as a monitor-mode radiotap field.
- No program sends the command and no driver handles `BSS_CHANGED_S1G_RI`, so the patches change nothing in how HaLow runs.

**They aren't upstream.** Mainline `include/uapi/linux/nl80211.h` (torvalds `master`, checked 2026-12-19) has neither identifier. As a control, it does have `S1G_NO_PRIMARY`, which was merged in January 2026.

**Porting them as written would break nl80211.**
- On 6.18.67, 0022 fails 6 of its 11 hunks and 0023 fails 2 of 9.
- 0022 inserts the command straight after `NL80211_CMD_SET_TID_TO_LINK_MAPPING` and the attribute straight after `NL80211_ATTR_S1G_PRIMARY_2MHZ`. In 6.18.67, 7 newer commands follow the first (`ASSOC_MLO_RECONF` to `NAN_SCHED_UPDATE_DONE`) and 12 newer attributes follow the second (`EPP_PEER` to `NAN_SCHED_UPDATE_SUCCESS`).
- Inserting at those points would renumber all of them, which breaks iw, hostapd and wpa_supplicant built against the standard header.
- A safe port would have to append both at the end. That gives numbers that won't match upstream if the series is merged later.

If Morse userspace starts using Response Indication, take the version that lands upstream.

### 4.10 R13: Morse Micro on 25.12

**Summary.** Morse Micro HaLow can keep working on 25.12, but not with a straight port. Nine fixes are needed beyond the patch carry in 4.2 and 4.3 (M1, M2, M4, M5, M7, M8, M10, M11 and M15), and a tenth (M6) if the hardware test shows setup close to the 30 s limit:
- M1 breaks the image build on three boards. M4 breaks the rpcd build with 1.9's iwinfo, or loses S1G with stock iwinfo.
- M2, M5, M7, M8, M10 and M11 break or degrade a Morse feature at run time.
- M15 is housekeeping.

M2 and M4 together restore the C `iwinfo`. They were built and tested on 2026-12-19 (see "iwinfo on 25.12" after the gaps table). They also remove M3.

Each finding is marked:
- **Verified**: Claude checked it against the source, a dry run or the build tree.
- **Reported**: it comes from one of the four audit reports (kernel, versions, runtime, userspace builds) with file and line evidence, and was not re-checked by hand.

**How Morse fits together on 25.12.** Feed names are where the recipe that wins comes from: `openmanet_setup.sh` installs the openmanet feed first, so its recipes override morse-feed's (Reported, `scripts/feeds:559`).

| Layer | Package (feed, version on the 25.12 plan) | Role |
| --- | --- | --- |
| Kernel wireless | `kmod-mac80211` (core backports 6.18.67) + OpenMANET mac80211 patches | Mesh optimizations, ECSA, CHAN_IGNORE, NDP block ack (4.2, M12) |
| Driver | `kmod-mm6108` (openmanet, mm6108-2.2.2), `kmod-mm8108` (openmanet, mm8108-2.2.3) | Builds against core mac80211; registers HaLow as a **5 GHz** band (Verified: `mac.c:478`, `7517`) and maps S1G channels to 5 GHz channel numbers |
| Firmware and calibration | `mm6108-firmware`, `mm8108-firmware` (openmanet); `morse-board-config` (morse `main`, BCF set mm8108-2.2.3) | Chip firmware; board calibration files (BCF) |
| Regulatory | `morse-regdb` (morse `main`, v2.15.0) | Country, channel and op class tables that netifd-morse writes into the hostapd and wpa_supplicant configs |
| Userspace | `hostapd_s1g`, `wpa_supplicant_s1g`, `morsecli`, `smart-manager` (openmanet, mm8108-2.0.0) | AP, STA, mesh, the chip CLI, channel management |
| Runtime glue | `netifd-morse` (openmanet), `wifi-scripts` (core, with OpenMANET's `mac80211.uc` edit), `iwinfo`/`libiwinfo` (openmanet override: 25.12's source plus Morse's S1G support, C CLI; M2, M4) | Detects the radio, writes UCI, starts hostapd/wpa_supplicant; reports S1G to rpcd and LuCI |
| Mesh and UI | `openmanet_mesh11sd` (meshvisualizer), Morse LuCI apps, the OpenMANET/luci fork (`halow.js`) | Mesh topology, HaLow pages in LuCI |
| Board | base-files `01_sysinfo` (board_name for BCF choice), bcm27xx overlays, ramips DTS and patch 831 | Bus wiring, reset and power GPIOs, card detect |

| Board | Chip and bus | Morse-critical board items (Reported unless noted) |
| --- | --- | --- |
| ekh-bcm2711 | MM6108 SPI or SDIO, and MM8108 USB (all `=m`) | Overlays `mm_wlan` (991-0001) and `mm610x-spi` (991-0003); 991-0007 replaced by MorseMicro `000a77f5` |
| ekh-bcm2710 | MM6108 | Same overlays |
| raven | MM8108 (Verified: `boards/raven/target_diffconfig` lines 9-15) over USB | Overlay `raven` (991-0004) |
| halowlink2 | MM8108 SDIO (mt7621) | DTS and ramips 831 (non-removable SDIO); 831 dry run against the 25.12 `sd.c` is clean |
| ht-hd01-v2 | MM6108 SDIO (mt76x8) | DTS and ramips 831 |
| venice | MM8108 USB (imx) | None beyond the USB ID table |

**What Gateworks does, and why it isn't enough.** Gateworks runs Morse on unmodified upstream openwrt-25.12 with its gw-openwrt-packages `25.12` feed (`884f236`):
- driver mm8108-2.0.0 over USB, stock `kmod-mac80211`, `hostapd_s1g`/`wpa_supplicant_s1g` 2.0.0 and `morse_cli` 2.0.0;
- no netifd handler, no LuCI; the wiki recommends "avoiding the OpenWrt UCI layer" and starting `hostapd_s1g` by hand;
- it calls Morse's five mac80211 patches "unnecessary for most use cases including AP, STA, and 802.11s MESH".

That proves the driver builds and runs basic AP, STA and mesh on stock 25.12 mac80211. It does not cover what OpenMANET adds: netifd-morse, morse-mode, LuCI, the mesh optimizations, ECSA and CHAN_IGNORE. Those are OpenMANET's to carry and test. None of Gateworks' optional 25.12 patches touch wireless.

**Gaps and fixes.** "Where" is where the fix goes; OpenMANET/packages is preferred over core.

| # | Gap | Effect | Status | Fix | Where |
| --- | --- | --- | --- | --- | --- |
| M1 | `mm8108-firmware` and `morse-board-config` both install `bcf_mm8108_m20_us.bin` and `bcf_boardtype_0808.bin` | **Image build fails** on raven, halowlink2 and venice: `apk` refuses ("trying to overwrite … owned by mm8108-firmware") | Verified: the 24.10 BCF set (mm8108-2.0.0) has 22 files and neither of these; the 2.2.3 set has 24 including both; bytes identical (sha256 `84834f88…`); conflict reproduced in a real `apk add` | Drop the two install lines from `mm8108-firmware`, add `+morse-board-config` to its `DEPENDS`, bump `PKG_RELEASE` | packages |
| M2 | The 25.12 `iwinfo` command is a ucode script. It lacks the `nl80211 path`, `phyname path=` and `dot11ah` forms OpenMANET uses, and it fails on the Morse interface (M3; 4.8 item 2) | New installs record the radio by MAC, not path; `15-morse-wifi-re-enable` then can't bring HaLow back after a USB replug or chip reset; meshvisualizer falls back to wiphy 0 (correct only if Morse is phy0); the Pi setup AP and `mm_dumps.sh` lose the phy; openmanetd's Wi-Fi status falls back to `iw dev` | Verified: fix built and tested | The iwinfo package installs the C CLI whatever `WIFI_SCRIPTS_UCODE` is. wifi-scripts stops installing `/usr/bin/iwinfo` and `iwinfo.uc`. Keep `c57d48f` | packages override + 2-line core edit (D-M6) |
| M3 | 25.12 `iwinfo.uc` line 334 reads `bands['S1G'].modes` with no null check; the Morse phy has only a 5G band | `iwinfo` and `iwinfo wlh0 info` would error out | Verified (source) | None: M2 removes `iwinfo.uc` (Verified: the rebuilt wifi-scripts package has neither file) | — |
| M4 | libiwinfo: upstream `fddb8642` has no S1G (`ah`) support; MorseMicro/iwinfo `20baf99c` (used on 24.10) lacks the `he_chan_info`/`eht_chan_info` fields 25.12 rpcd reads (`iwinfo.c` 440-455) | Upstream: LuCI shows HaLow as a 5 GHz 11n/ac radio and the Morse LuCI pages can't find it. Fork: **rpcd does not compile** | Verified: merged source built; every libiwinfo user builds against it | Merge `20baf99c` into `fddb8642` (7 conflict blocks resolved, 2 Morse bugs fixed). Carry it as one patch, with 1.9's Morse-adapted `100-multi_radio.patch` and ABI `20261219` | packages override (D-M5) |
| M5 | 25.12 netifd numbers interfaces `01`, `02`, … (`wireless-device.uc:119`); 24.10 used `0`, `1` | netifd-morse `morse.sh:1006` treats the first AP as a secondary BSS, so RAW is never configured | Verified (both sources) | Pick primary with a "first AP seen" flag instead of comparing the key to `0` | packages |
| M6 | 25.12 netifd stops a wireless handler after 30 s (`wireless-device.uc:13`), then tears down and retries; 24.10 had no limit | Morse setup can reload the module (`sleep 5`), load firmware and start daemons; if it runs past 30 s it loops | Verified that the limit exists; setup time not measured | Measure setup time on each board; if close, move the module reload out of setup | hardware test |
| M7 | `94_openmanet_setup_wifi` looks for `disabled=1` on the wifi-device; 25.12 `mac80211.uc` puts `disabled` on the wifi-iface (line 115) | The OpenMANETSetup onboarding AP is never created on ekh-bcm2711 and ekh-bcm2710 | Verified (both sources) | Test `wireless.default_<radio>.disabled`. Its `iwinfo nl80211 phyname path=` call works again with M2 | packages |
| M8 | Morse LuCI (ekhwizards) needs `halow.js`, which only the OpenMANET/luci fork has | HaLow LuCI pages missing until the fork is rebuilt for 25.12 | Reported | R9 | luci fork |
| M9 | OpenMANET's `mac80211.uc` Morse skip | Without it, `/sbin/wifi config` writes a second, enabled `type=mac80211 band=5g` radio on the Morse phy, because the driver reports 5 GHz and `mac80211.uc` runs before `detect_morse` | Verified (driver band; fork's skip at `mac80211.uc` lines 35-38) | Carry (already planned in 4.2); it must not be dropped | core patch |
| M10 | Morse userspace is mm8108-2.0.0 but the drivers are 2.2.x and morse-regdb is v2.15.0 | Channel maps disagree for KR, SG and JP 850 MHz: wrong channel or wrong frequency (KR ch1: hostapd 2.0.0 HT132, driver 2.2.3 HT36 at 917.5 MHz). US, AU, NZ, CA, IN and BR agree | Verified for KR and the regdb rows; other countries Reported | Move `hostapd_s1g`, `wpa_supplicant_s1g`, `morsecli` and `smart-manager` to mm8108-2.2.3, Morse's matched set: take morse-feed `main`'s hostap patches and add OpenMANET 950 (dry run 16/16, Reported) | packages |
| M11 | EU/GB 2 MHz channels 2 (864 MHz) and 6 (866 MHz) are gone in the 2.2.x drivers and regdb v2.15.0 | A node upgraded with such a config can't find regulatory data and its HaLow interface stays down | Verified (regdb v2.7.0 has both rows, v2.15.0 has neither) | A uci-defaults migration moving EU/GB 2 MHz ch2/ch6 to a valid channel or `auto`, plus a release note | packages |
| M12 | mac80211 patches Morse uses: 999-0025 (`IEEE80211_CHAN_IGNORE`), 999-0006 and 999-0007 (S1G ECSA timing), 999-0018 (NDP block ack) | Without 0025, hostapd can pick channels the firmware rejects. Without 0006/0007, channel switches go early or late when `dtim_period > 1`. Without 0018 the driver rewrites the frames itself (works) | Reported | Port all four (0025: `BIT(31)` is free in 6.18.67; 0006: one-line re-port; 0007: drop hunk 1, keep hunk 2) and rebuild the drivers with them | core patch |
| M13 | 902-00001 (`S1G_NO_PRIMARY`) | None: already in 6.18.67 | Verified | Drop (4.2 corrected) | — |
| M14 | Kernel options the driver packages need: `DEV_COREDUMP` (selectable only with generic 981), CRC7, SDIO, SPI on MM6108 boards | Without them the driver packages can't build or load | Reported; only bcm2711 was built | Carry generic 981; build all five targets | core patch |
| M15 | OpenMANET has two recipes (`morsecli`, `morse_cli`) that both install `/sbin/morse_cli` | None today: every board selects only `morsecli`. Installing both would fail under APK | Verified (board configs, both Makefiles) | Retire `morse_cli` | packages |
| M16 | HS2.0 helper functions were removed from 25.12 `hostapd.sh` | Only matters with `hs20=1` | Reported | None unless HS2.0 is used | — |
| M17 | OpenMANET's S1G edits to the shell `mac80211.sh`, `netifd-wireless.sh` and parts of `hostapd.sh` | None: on 25.12 the ucode handler replaces `mac80211.sh`, and netifd-morse writes those settings itself | Reported | Drop at port time | — |

**iwinfo on 25.12 (M2, M4): built and tested 2026-12-19.** The requirement is that "iwinfo must work for all scripts and openmanetd that relies on it." Everything here is Verified in the v25.12.7 test tree for bcm2711 (aarch64) unless marked otherwise.

*Who uses it.*

| How | Callers | Needs |
| --- | --- | --- |
| `iwinfo nl80211 phyname path=<path>` | netifd-morse `lib/wifi/morse.sh:60`, `lib/netifd/wireless/morse.sh:714` and `:1441`; bsp-bcm271x `94_openmanet_setup_wifi:26`; morse-bundle `mm_dumps.sh:81` | C CLI |
| `iwinfo nl80211 path <phy>` | netifd-morse `lib/wifi/morse.sh:38` | C CLI |
| `iwinfo dot11ah phyname path=<path>` | meshvisualizer:37 | C CLI with Morse's `dot11ah` backend |
| `iwinfo <dev> assoclist`, `iwinfo <dev> info` | ht-service `checkstatus` 105, 147, 183, 207, 211 and 252; `mm_dumps.sh:223` | CLI with S1G |
| `iwinfo` (no arguments) | openmanetd `internal/frontend/handlers.go:480`, which reads the `ESSID:`, `Mode:` and `Channel:` lines | CLI with S1G |
| ubus `iwinfo` (rpcd-mod-iwinfo) | openmanetd `internal/iwinfo/iwinfo.go:222` and `244` (`devices`, `info`); morse-wireless-defaults and morse-client-config (`countrylist`); morselinkeval `collect.uc` (`assoclist`); LuCI `network.js`, `widgets.js`, `channel_analysis.js`, `morseui.js` and `rangetest.js` | libiwinfo with S1G |
| libiwinfo directly | rpcd-mod-luci (`dlopen`), luci-bwc (luci-mod-status), collectd-mod-iwinfo, libiwinfo-lua (luci-app-morseconfig, luci-mod-network) | libiwinfo with S1G |

*What changes.*
1. **An iwinfo override in the openmanet feed.** It uses 25.12's iwinfo Makefile and source (`fddb8642`), with these changes:
   - `010-morse-s1g.patch`: the merge of MorseMicro/iwinfo `20baf99c` into `fddb8642` (19 files, +2,816/−315 lines).
   - 1.9's `100-multi_radio.patch` instead of 25.12's. It is the same change, but it keeps Morse's hostapd config path `/var/run/hostapd-%s-%s.conf`; 25.12's version fails 1 of its 4 `iwinfo_nl80211.c` hunks on the merged source.
   - `IWINFO_ABI_VERSION` goes from `20230701` to `20261219`. Morse changes `struct iwinfo_ops`, so this library must not satisfy packages built against stock libiwinfo. Morse's fork did the same with `20250326`.
   - The `iwinfo` package installs `/usr/bin/iwinfo` and selects libiwinfo whatever `WIFI_SCRIPTS_UCODE` is.
   - `PKG_RELEASE` goes from 1 to 2.
   - `openmanet_setup.sh` line 228 changes from `feeds install -f -p morse iwinfo` to `-p openmanet`. A feed can override a core package only with `-f` (`scripts/feeds`: "use -f to force"). The morse feed has no iwinfo (checked at `fc332b0` and at `main`), so the line does nothing today; 1.9 builds MorseMicro/iwinfo from the core Makefile instead.
2. **wifi-scripts (core edit).** After copying `files-ucode`, the Makefile deletes `usr/bin/iwinfo` and `usr/share/ucode/iwinfo.uc`, and `PKG_RELEASE` goes from 2 to 3.
   - APK refuses two packages that own the same file, and only `/usr/bin/iwinfo` imports `iwinfo.uc`.
   - A feed copy of wifi-scripts would be 34 files and 12,059 lines to keep in step (D-M6).
3. **Keep `c57d48f`** (`+iwinfo` in netifd-morse). It is what makes `iwinfo=y` on every board.

*The merge.*
- MorseMicro/iwinfo has 43 commits on top of upstream `b94f066e` (2024-10-20), and upstream has 26 more up to `fddb8642`.
- One merge of `20baf99c` gave 7 conflict blocks in 4 files: `devices.txt` (1), `include/iwinfo.h` (1), `iwinfo_cli.c` (3) and `iwinfo_nl80211.c` (2).
  - *Kept from both sides:* `devices.txt` and `iwinfo.h`, so the HE, EHT and S1G channel info all survive.
  - *Taken from upstream:* the 6 GHz width formatting, and the hostapd frequency fallback with its op-class argument.
  - *Kept in the scan parser:* upstream's extension-element case alongside Morse's RSNXE and S1G cases.

*Two Morse bugs, fixed in the merge.* 1.9 ships both.
- **Scan parser:** the RSNXE case (`case 244`) falls through into the S1G operation case (`case 232`). The merge adds a `break`. Evidence: 1.9's source tarball, `iwinfo_nl80211.c` lines 2766-2774.
- **Frequency fallback:** the hostapd fallback computes `MHZ_TO_KHZ(nl80211_channel2freq(...))`, but `nl80211_channel2freq` already returns kHz in both trees. When iwinfo falls back to hostapd's config, the frequency comes out 1000 times too large. The merge takes upstream's call.

*Results.*
- **Builds:** libiwinfo, libiwinfo-lua, iwinfo, rpcd with rpcd-mod-iwinfo, rpcd-mod-luci, luci-mod-status (luci-bwc), collectd-mod-iwinfo and wifi-scripts all build with exit 0. None of the logs has an implicit-declaration or incompatible-pointer warning.
- **Library:** it exports `dot11ah_ops` and the S1G helpers, and `devices.txt` has 8 Morse Micro entries, including `USB-MM810x`. rpcd-mod-luci `dlopen`s `/usr/lib/libiwinfo.so*` and looks up 9 symbols; all 9 are exported.
- **Packages:** `iwinfo` contains `/usr/bin/iwinfo`. wifi-scripts contains neither `iwinfo` nor `iwinfo.uc`. rpcd-mod-iwinfo, luci-mod-status and collectd-mod-iwinfo depend on `libiwinfo20261219`.
- **Install test:** `apk add` of iwinfo, wifi-scripts, rpcd-mod-iwinfo, libiwinfo-lua, collectd-mod-iwinfo, rpcd-mod-luci and luci-mod-status, with their dependencies (46 packages), into an empty root. No conflict; `/usr/bin/iwinfo` is the aarch64 C binary and belongs to `iwinfo`.
- **Run test:** the CLI ran under qemu-user (aarch64) against a fake sysfs, with phy0 on an SDIO path:

  | Command | Output |
  | --- | --- |
  | `iwinfo` | nothing, exit 0 (no radio) |
  | `iwinfo nl80211 path phy0` | `platform/soc/fe300000.mmc/mmc_host/mmc1/mmc1:0001/mmc1:0001:1` |
  | `iwinfo nl80211 phyname path=…`, `iwinfo dot11ah phyname path=…` | `Phy not found`: the phy name comes from the kernel over nl80211, and the test has no radio |
  | `iwinfo wlan0 assoclist` | `No such wireless device: wlan0` |
  | `iwinfo bogus phyname path=x` | `No such wireless backend: bogus` |

- **Same code as 1.9:** 1.9's source is MorseMicro `20baf99c` plus 1.9's multi-radio patch. These functions in the merged source are byte-identical to it:
  - in the CLI: `main`, `lookup_phy`, `lookup_path`, `print_info`, `print_assoclist`, `print_countrylist`, `print_freqlist`, `format_frequency` and `format_channel`;
  - in libiwinfo: the phy lookup (`nl80211_phy_path_str`, `nl80211_phy_idx_from_path`, `_from_macaddr` and `_from_uci`, `nl80211_phyidx2name`, `nl80211_lookup_phyname`), `nl80211_probe`, `dot11ah_probe`, and the assoclist, noise, channel, mode, htmode, txpower, encryption and countrylist functions.

  Two functions differ: `nl80211_get_frequency` (the kHz fix above) and `nl80211_get_ssid` (upstream's `ssid2` fallback).
- **Morse detection:** the `dot11ah` backend claims an interface when its driver link contains `/morse_`. mm6108 2.2.2 and mm8108 2.2.3 register `morse_sdio`, `morse_usb` and `morse_spi`. For noise it runs `morse_cli -i <if> stats -u`; `/sbin/morse_cli` comes from `morsecli`, which every board selects.
- **ubus:** the `iwinfo` ubus object comes from rpcd-mod-iwinfo; wifi-scripts registers none. 1.9 carries no rpcd patches, and 25.12's rpcd `iwinfo.c` differs from 1.9's only by a `tolower` cast, the HE/EHT scan output and the survey call.

**Considered and not recommended: `CONFIG_WIFI_SCRIPTS_UCODE=n`.** Turning it off would put the C `iwinfo` command back, but it isn't a fix:
- M5, M6, M7 and M9 remain, because `wireless-device.uc` and `mac80211.uc` are in wifi-scripts' always-installed `files/` (Verified).
- It would move every non-Morse radio onto the shell `mac80211.sh` handler, which is no longer 25.12's default.
- M2 restores the C command without changing the wireless stack.

**Not a 25.12 problem, but it affects 1.9.** The 24.10 line (packages `1.9.0-dev`) pairs the 2.2.x drivers with morse-regdb v2.7.0 (feed pin `fc332b01`) and userspace 2.0.0. The regdb and hostapd offer EU/GB 2 MHz ch2/ch6 and the old KR map, which the 2.2.x drivers no longer have (Verified: regdb rows, firmware `feeds.conf.default` pin). This mix has never shipped in a release (1.8.1 was a matched 2.0.x set). A 1.9 release should not ship it untested.

**Decisions needed.**
- **D-M1:** fix M1 by removing the duplicate BCF install from `mm8108-firmware`.
- **D-M2:** keep the approved `c57d48f`. With M2 it puts the C `iwinfo` in every image. (Withdrawn: the earlier proposal to replace it with a sysfs helper. The requirement of 2026-12-19 needs the command itself.)
- **D-M3:** move Morse userspace to mm8108-2.2.3 (M10).
- **D-M4:** add the EU/GB 2 MHz migration (M11).
- **D-M5:** where the merged iwinfo source lives. The merge itself is now required (M4). Choose one:
  - **Recommended:** `010-morse-s1g.patch` in the openmanet feed's iwinfo override. This is what was tested, and it needs no new repository.
  - An OpenMANET fork of iwinfo carrying the merge commit. It needs a new GitHub repository and a push.
- **D-M6:** where the wifi-scripts change lives. Choose one:
  - **Recommended:** a 2-line core edit in the firmware tree, against the standing preference for feed overrides.
  - A feed copy of the whole package (34 files, 12,059 lines), which would have to follow every 25.12 update.
- 900-0022 and 900-0023 (4.9) are still open.

**Hardware test plan (per chip and bus).**
- **Boards:**
  - MM8108 USB: venice, raven, ekh-bcm2711.
  - MM8108 SDIO: halowlink2.
  - MM6108: ekh-bcm2710, ekh-bcm2711, ht-hd01-v2.
1. Boot: `dmesg` has no firmware version error; the BCF loaded matches the board.
2. Fresh install: `/etc/config/wireless` has exactly one Morse radio and no extra `mac80211` radio on the Morse phy (M9); it records the radio's path (M2).
3. Sysupgrade from 1.9.x keeping config: HaLow comes up on first boot with the old `path`-only config.
4. 802.11s mesh with SAE: link, throughput, peer reconnect after reboot; mesh topology in LuCI (meshvisualizer).
5. AP and STA: association, the first AP is primary (M5), DPP push button.
6. Setup time from `logread` timestamps is well under 30 s, including a module reload (M6).
7. USB replug or chip reset: HaLow comes back by itself (M2).
8. Each `iwinfo` form in the "Who uses it" table, `ubus call iwinfo info`, LuCI wireless status and the Morse LuCI pages show HaLow correctly, with its channel and frequency in the 900 MHz band (M2, M4, M8).
9. Channels: US 1/2/4/8 MHz with the centre frequency checked; EU with DCS and a smart-manager channel switch; one channel per op class for KR, SG and JP if any users there.
10. An EU 2 MHz ch2 config upgraded from 1.8.1 or 1.9 is migrated (M11).
11. Mixed mesh: a 1.8.1 node with a 25.12 node, A-MSDU on and off (the 2.2.x vendor IE changed a bit's meaning; Reported).
12. Pi onboarding: the OpenMANETSetup AP appears on a fresh ekh image (M7).

**Not verified yet.**
- Anything on hardware.
- Driver builds for bcm2710, mt7621, mt76x8 and imx, and any build with the M12 patches.
- Whether the mm6108 driver also registers a 5 GHz band (only mm8108 was read; the 24.10 OpenMANET edits suggest it does).
- The C `iwinfo` ran only under qemu-user, which tested argument parsing and `nl80211 path` against a fake sysfs. Phy-name lookups, `info` and `assoclist` need a live radio (hardware test 8). Only aarch64 was built.
- The OpenMANET/luci fork (R9).
