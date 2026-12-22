# OpenMANET 1.10: Migration from OpenWrt 24.10 to 25.12

**Status:** Approved by the user on 2026-12-20, as a whole. Research items R1, R2, R3, R4, R8 and R10 are done (section 4). R13 (Morse Micro) is done except for the hardware tests (4.10), and its userspace build check (U) is folded in. On 2026-12-19 a patch policy became a requirement (section 1). All patches were checked against it on 2026-12-19: Morse hostap (4.10), mac80211 (4.2, 4.9, M12) and the core hostapd and wifi-scripts edits (4.2, M17). Every OpenMANET patch is now ported, carried, or shown to be already upstream; only dead code and non-working parts are dropped, each named and confirmed on 2026-12-20. D-M1's calibration condition holds on all six boards (4.10), and that check found a new boot-order risk (M18), whose fix was approved on 2026-12-20 (D-M7). R7 (sysupgrade from 1.9.x) is done except for its hardware tests (4.11): it lists 16 findings (S1–S16), the port found two more (S17, S18), and its 8 decisions (D-S1 to D-S8) were approved on 2026-12-20. R5 (APK repository setup on the device) is done (4.12), and its 4 decisions (D-A1 to D-A4) were approved on 2026-12-20. R6 (APK signing key and CI signing) is done (4.13), and its 5 decisions (D-K1 to D-K5) were approved on 2026-12-20. On 2026-12-20 the package upload became a requirement: the 25.12 release must not overwrite the 24.10 packages (section 1, R12). The GitHub Pages changes are deferred until the user chooses a new storage system: 4.14 records the facts for that choice. The publish job stays on the 25.12 branch (D-P1 was rejected on 2026-12-20), and updating it for the new storage blocks the first 1.10 release. R9 (OpenMANET/luci on 25.12) is done (4.15): 1.9's LuCI is Morse Micro's LuCI for 23.05.5, and its 3 decisions (D-L1 to D-L3) were approved on 2026-12-20. R11 (the Gateworks feed on 25.12) is done (4.16): pin the Gateworks `25.12` tip, and its 2 decisions (D-G1, D-G2) were approved on 2026-12-20. R12 (CI workflows) is done (4.14 and 4.17): the APK key step and the release outputs are ready for 25.12, and its 4 decisions (D-C1 to D-C4) were approved on 2026-12-20, with raven kept out of CI as in 1.9 (D-C1 (b)). With R12, every research item (R1–R13) is done. On 2026-12-20 the user confirmed that the storage choice stays deferred. The port and its board builds don't need it, but hardware tests 20 and 22 and the first 1.10 release wait for it (4.14). What remains is approval of the whole plan, then the port, its board builds and the hardware tests. The OpenMANET/packages fixes from 4.8 are approved and committed locally (section 1). On 2026-12-19 a working `iwinfo` command became a requirement: 4.10 now restores the C `iwinfo` with Morse's S1G support, built and tested in the 25.12 test tree, and `39b6e32` is needed for it. The port started on 2026-12-20, after the approval. The packages step (step 22) found ten non-Morse packages that the OpenMANET feed overrides and the plan didn't cover; 4.18 lists them, with one security fix made (avahi). On 2026-12-20 all six boards built cleanly on openmanet-build and passed their image checks (step 23), which meets this phase's sign-off condition; the hardware tests remain. The first boot on hardware then failed: netifd hung while loading the two wireless handler scripts, and a porting mistake was found with it (step 25, both fixed). The review of the port that followed found more mistakes (5.1). Those with a clear fix are fixed, and all six boards were rebuilt and checked again (step 26). On 2026-12-21 the user approved every change that makes 1.10 behave like the working 1.9 firmware. Step 27 restored 24.10's boot order and 24.10's wireless-core behaviour for Morse radios and fixed the other findings that had a 1.9 behaviour to restore (5.1); all six boards were rebuilt and checked again. Step 28 checked the plan and every change OpenMANET 1.9 makes against the work, file by file, restored the 1.9 behaviour that was still missing (5.1, AU-1 to AU-12), refreshed the OpenMANET mac80211 patches so that they apply exactly, and rebuilt and checked all six boards again. The findings left (5.1) are presented to the user with recommendations. Step 29 moved the golang, tailscale and gpsd overrides to 25.12's versions at the user's request, keeping OpenMANET's changes and 1.9's behaviour, and rebuilt and checked all six boards again. The node and avahi overrides (4.18) and halowlink2's smaller free space (SP-2) are presented to the user with recommendations. On 2026-12-21 the user accepted SP-2, kept node as in 1.9 and chose to move avahi to 25.12's version. Step 30 did that, keeping OpenMANET's `avahi-daemon.conf` and the `libavahi-compat-libdnssd` package, and rebuilt and checked all six boards again. On 2026-12-22 the user asked for a review of the whole port from the beginning, with nothing assumed. Step 31 did that (5.2): it fixed the defects that changed 1.9's behaviour, except OF-A and IMG-1, which wait for the user's decision, and three upstream changes recommended to keep (SC-1, F-k, F-l); built 1.9 reference images of all six boards for comparison; and rebuilt and checked all six 1.10 boards again.
**Date:** 2026-12-19
**Branches (local only, not pushed):**

| Repo | Branch | Base | Commit |
|---|---|---|---|
| OpenMANET/firmware | `1.10.0-dev` | `origin/1.9.0-dev` | `79f313d7` |
| OpenMANET/packages (`/home/corey/packages`) | `1.10.0-dev` | `origin/1.9.0-dev` | `e387cea` |
| OpenMANET/luci (`/home/corey/luci`) | `25.12` | `openwrt/luci` `openwrt-25.12` at `4574ce50` plus MorseMicro/luci `mm/openwrt-24.10.8` (4.15, D-L1) | `e841f7775ae0` (pinned by `2ff40b0b`; `a5f786453bf2` until step 31) |

---

## 1. Decisions (from the interview)

| Topic | Decision |
|---|---|
| Deliverable | Plan first. After approval, port and build. |
| Upstream base | OpenWrt tag `v25.12.7`. Feeds pinned to the commits in v25.12.7's `feeds.conf.default`. |
| Package manager | Move to **APK** (the upstream default). |
| APK signing key | Generate the production ECDSA key pair on openmanet-build. Never print the private key. The user loads it into GitHub secrets. How: 4.13 (D-K1). |
| Version strings | `CONFIG_VERSION_NUMBER="25.12"`, `CONFIG_VERSION_CODE="1.10.0"`. Packages publish under `packages-repo/25.12/`. |
| Morse feed | Move the pin from `fc332b0` to `main`. |
| mac80211 (6.12.61 → 6.18.67) | Research first, then recommend. |
| Boards that must build | ekh-bcm2711, ekh-bcm2710, halowlink2, ht-hd01-v2, venice, raven |
| Sign-off for this phase | Every board builds cleanly with all configured packages. **Required** (2026-12-20): the work counts as successful only when all six boards build successfully on openmanet-build. |
| Upgrade path | **Required:** a 1.9.x device can sysupgrade to 1.10 and keep its config, on every board. |
| Packages missing or broken in 25.12 | Use a replacement or a small patch, and report each change with evidence. |
| Commit structure | One commit importing stock v25.12.7, then one commit per OpenMANET customization area. |
| Disk | Allowed to delete `build_dir` and `staging_dir` in `/home/corey/firmware`; keep `dl/`. |
| Git | Everything stays local until review. Ask before any push or PR. |
| OpenMANET/packages fixes (4.8) | Approved 2026-12-19. Committed on packages `1.10.0-dev`, local only: `0eb1bd7` adds `+rpcd` to openmanet-morse-stack and both themes; `39b6e32` adds `+iwinfo` to netifd-morse (empty on stock 25.12; with 4.10 M2 it puts the C `iwinfo` in every image, D-M2); `bbf6fcd` changes luci-app-rangetest to `+uhttpd +uclient-fetch`. |
| aiohttp stack (4.8) | Package it in the OpenMANET feed: aiohttp, multidict, yarl, propcache and aiohappyeyeballs, plus aiosignal 1.4.0. Decided 2026-12-19. |
| morse-feed version fixes (4.6) | Carry them as patches applied to morse-feed. Decided 2026-12-19. |
| hostapd S1G/DPP series (4.2) | Port it to 25.12. Decided 2026-12-19. |
| Patch policy | **Required** (2026-12-19): a patch may be dropped only if it is already included upstream or is not functional. A patch needed for Morse Micro operation must be ported. A custom patch outside the normal OpenWrt patches must be ported and kept. Four partial removals under this policy were confirmed on 2026-12-20: the first hunk of 999-0007 (M12), the wpa_supplicant half of 621, the dead function wpas_ubus_notify_type, and the 4th freq_info argument in hostapd.uc (4.2). |
| mac80211 900-0022 and 900-0023 (4.2) | Port them: the patch policy covers them, as custom Morse patches that are not upstream. Ported and compile-tested 2026-12-19 (4.9). |
| Kernel modules that no longer exist (4.8) | Remove the requests in the port's board-config commit. Decided 2026-12-19. |
| docker on halowlink2 and ht-hd01-v2 (4.8) | Accept: no docker on the MIPS boards. Decided 2026-12-19. |
| Morse Micro | **Required:** all Morse Micro functionality must keep working, and every dependency between OpenMANET and Morse Micro must be understood (R13). |
| `iwinfo` | **Required** (2026-12-19): `iwinfo` must work for every script and for openmanetd (4.8 item 2, 4.10 M2 and M4). |
| DHCP client identity (4.11 S9) | Restore the 24.10 behaviour with 25.12's `sendclientid` option. Decided 2026-12-20. Applied with a 2-line core edit to netifd's `dhcp.sh` and odhcp6c's `dhcpv6.sh` (D-S7, approved 2026-12-20). Since step 27, LuCI leaves `sendclientid` unset when an interface is saved (P-1). |
| Sysupgrade decisions (4.11) | Approved 2026-12-20, as recommended: D-S1 (halowlink2 compat 1.1), D-S2 (venice GW82xx-2x), D-S3 (restored-wireless marker on every board), D-S4 (`morse.sh` and Morse's EU migration in netifd-morse), D-S5 (M11 widened to every lost channel), D-S6 (port Morse's uhttpd reverse-proxy patch), D-S7 (the DHCP core edit) and D-S8 (packages fixes S10–S12). |
| Morse decisions (4.10) | Approved 2026-12-19: D-M1, on condition that every device still gets its correct calibration (BCF) files (checked: it holds on all six boards, 4.10); D-M2 (keep `39b6e32`); D-M3 (Morse userspace to mm8108-2.2.3); D-M4 (EU/GB 2 MHz migration); D-M5 (merged iwinfo as a patch in the openmanet feed); D-M6 (2-line wifi-scripts edit in the firmware tree). Approved 2026-12-20: D-M7 (the M18 boot-order fix). |
| APK repository decisions (4.12) | Approved 2026-12-20, as recommended: D-A1 (OpenMANET's lines in `customfeeds.list`), D-A2 option (b) (upstream feed lines tagged `@openwrt`), D-A3 (venice's stale `CONFIG_VERSION_REPO` deleted) and D-A4 (`luci-app-package-manager` replaces `luci-app-opkg`). |
| APK signing decisions (4.13) | Approved 2026-12-20, as recommended: D-K1 (production key made on openmanet-build as the first port step), D-K2 option (a) (indexes signed in the release build), D-K3 (one secret, `APK_SIGNING_KEY`), D-K4 (no usign key on the 25.12 branch) and D-K5 (a release build fails without the right key). |
| LuCI decisions (4.15) | Approved 2026-12-20, as recommended: D-L1 option (a) (a new OpenMANET/luci branch `25.12` from upstream `4574ce50` plus MorseMicro/luci `mm/openwrt-24.10.8`), D-L2 option (a) (`halow.loadChannelMap` kept in `halow.js` as an OpenMANET commit) and D-L3 option (a) (Morse's 24.10.8 EU and GB rules; `9dc50bf` not ported). |
| Gateworks decisions (4.16) | Approved 2026-12-20, as recommended: D-G1 (the Gateworks feed pinned at `884f236`, the tip of its `25.12` branch) and D-G2 option (a) (25.12 builds on openmanet-build get their own download folder; applied to the 25.12 test tree the same day). |
| CI decisions (4.17) | Approved 2026-12-20: D-C1 option (b) (raven stays out of the release and PR workflows, as in 1.9), D-C2 (the PR workflows also watch `boards/common/**`, `patches/<board>/**` and `scripts/openmanet_setup.sh`), D-C3 (OpenMANET's CI changes re-applied, its `formal.yml` kept, 25.12's four new upstream CI files removed, `labeler.yml` dropped with upstream) and D-C4 (the firmware's 25.12 release branch is `25.12`). |
| Package upload | **Required** (2026-12-20): packages are uploaded to packages-repo as part of each firmware release. The upload must be updated for 25.12, and it must not overwrite the 24.10 packages already there (R12). **Deferred** (2026-12-20): the user will choose a new storage system for the 25.12 packages, so the GitHub Pages changes wait until then. Confirmed again on 2026-12-20 ("Continue to defer new storage system"): the port and its board builds don't need the storage, but hardware tests 20 and 22 wait for it. The publish job stays on the 25.12 branch (D-P1 rejected, 2026-12-20). Until it's updated for the new storage, any run of the release workflow on that branch would overwrite the 24.10 packages, so that update blocks the first 1.10 release (4.14). |
| Plan approval and execution | **Approved** (2026-12-20): the whole plan. During the port, a claim that proves wrong is checked again, corrected in this plan and recorded in Waypoint. Assumptions are never acceptable. |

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
| mac80211 backports | 6.12.61 (+35 fork patches) | 6.18.67 | `package/kernel/mac80211/Makefile` `PKG_VERSION` |
| Package manager | OPKG (`USE_APK` depends on `BROKEN`) | APK, `USE_APK` default `y` | `config/Config-build.in` |
| Default feeds | packages, luci, routing, telephony | adds **video** | `feeds.conf.default` |

- The `openwrt-25.12` branch head (`28b2ec11`, "OpenWrt v25.12.7: revert to branch defaults") differs from the tag in only 5 files.
- In v25.12.7, OPKG can still be selected (`USE_APK` is a plain bool there). That path hasn't been build-tested, and APK is the chosen direction anyway.

### 2.3 Fork changes that need porting (vs `aa8e6a95`)

*From `git diff --name-status aa8e6a95 1.10.0-dev`, limited to the build system, packages and the three hardware platforms in use. These are file counts; checking each one is research item R2.*

| Area | Added or modified |
|---|---|
| `package/kernel/mac80211/patches` | 35 added (the Makefile change is only `PKG_RELEASE`) |
| `package/kernel/mt76/patches` | 10 added, plus the `mt7915e` install hook in the Makefile |
| `package/network/services/hostapd` | 14 patches added, plus edits to the Makefile, Config.in, `hostapd.uc`, `build_features.h` and the ubus sources |
| `package/network/config/netifd` | 4 patches, plus edits to `init.d/network` |
| `package/network/config/wifi-scripts` | 5 files modified (`hostapd.sh`, `netifd-wireless.sh`, `mac80211.sh`, `mac80211.uc`, `wifi-detect.uc`) |
| `target/linux/bcm27xx` | 7 kernel patches, 9 `ekh01` distroconfig files, base-files, image Makefile, `cmdline.txt`, kernel configs, the target `Makefile` (CI subtarget filter), `modules/video.mk` (unicam kmod) |
| `target/linux/ramips` | DTS `mt7621_morse_halowlink2.dts`, `mt7628an_heltec_ht-hd01-v2.dts` (**not in upstream 25.12.7**), 3 kernel patches, image `.mk` files, mt7621 and mt76x8 kernel configs, board.d network setup for both boards |
| `target/linux/imx` | cortexa53 image, kernel config and board.d network edits |
| `target/linux/generic` | hack-6.6 and pending-6.6 edits |
| Kernel module packages | `pwm.mk` added; `i2c.mk`, `leds.mk`, `video.mk` modified |
| Other packages | `rpi-firmware-nonfree` added; uhttpd (1 patch, plus config and init edits), iw (1 patch), iwinfo (Makefile and `100-multi_radio.patch` edits); the base-files banner |
| Build system | `include/feeds.mk`, `include/version.mk`. The diff also lists `rules.mk`, `scripts/feeds`, `scripts/ext-tools.sh` and `scripts/patch-kernel.sh`, but those are later upstream 24.10 commits, not OpenMANET changes (upstream drift, 4.1; rechecked 2026-12-20) |
| OpenMANET-only | `boards/`, `patches/<board>/`, `scripts/openmanet_setup.sh`, `.github/workflows/` |

### 2.4 Custom repo setup (needs a full rework for APK)

- **On the device** (OpenMANET/packages `1.9.0-dev`, `boards/bsp-common/files/`):
  - `uci-defaults/15_openmanet_custom_feeds` writes `/etc/opkg/customfeeds.conf` with `src/gz` lines pointing at
    `https://openmanet.github.io/packages-repo/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}/openmanet` and `.../targets/${DISTRIB_TARGET}/packages`.
  - `init.d/openmanet-opkg-key` installs the usign public key `/etc/opkg/keys/a0e0dd4a324a953d` on every boot.
- **In CI** (`.github/workflows/build-firmware.yml`, `build-release.yml`): package indexes are signed with usign (`USIGN_PRIVATE_KEY` / `USIGN_PUBLIC_KEY` secrets) and published to `OpenMANET/packages-repo` under the hard-coded path `24.10/`. R6 replaces the usign signing with APK signing (4.13).
- **In the build system** (`include/feeds.mk`, `include/version.mk`): the fork adds a custom repo URL (`%p`, `CONFIG_VERSION_REPO_CUSTOM`, `CONFIG_FEEDS_WITH_CUSTOM_REPO`) to the **OPKG** feed generator only. No Kconfig option defines either setting anywhere in the tree, so this code can't currently be turned on.
- In v25.12.7, `include/feeds.mk` has a separate `FeedSourcesAppendAPK` that writes `.../packages.adb` URLs. The fork's custom-repo hook would have to be re-added there if it's kept. **R5's design (4.12):** the feed script writes APK lines into `customfeeds.list`, bsp-common ships the APK public key, and `luci-app-package-manager` replaces `luci-app-opkg`.

### 2.5 Feed status

*From `git ls-remote --heads` on each repo, 2026-12-19.*

| Feed | Today on 1.10.0-dev | 25.12 availability |
|---|---|---|
| openmanet (OpenMANET/packages) | `;1.9.0-dev` (tracks the branch) | needs `1.10.0-dev` work (branch created locally) |
| morse (MorseMicro/morse-feed) | `^fc332b0` (2026-05-03) | only a `main` branch; `main` = `c6d0267` (2026-10-14), 116 commits ahead |
| gateworks | `^d1d23cd`, the tip of its `24.10` branch (4.16) | has a **`25.12`** branch; its tip is `884f236` (2026-07-27; clone, 2026-12-20) |
| packages, routing, telephony | openwrt `24.10` commits | `openwrt-25.12` branches exist; the v25.12.7 pins come from its `feeds.conf.default` |
| luci (OpenMANET/luci fork) | `^53e6515`, which is MorseMicro/luci `mm/openwrt-23.05.5` (4.15) | branches `mm-23.05` (default), `24.10`, `24.10-mm-merge`, `main` and `codex/eu-mesh-channels` (clone, 2026-12-20); **no 25.12 branch** |
| video | not used | new upstream feed in 25.12 |

- Morse Micro's own OpenWrt tree (`MorseMicro/openwrt`) has no 25.12-based branch; the newest are `mm/v24.10.5` and `mm/v24.10.8`.

### 2.6 Morse drivers (corrects the README)

- The `1.10.0-dev` README says "Morse Micro Drivers 2.0.x". **That is out of date.**
- The HaLow drivers boards actually use come from the **OpenMANET feed**:
  - `morse-micro/mm6108-driver` → `kmod-mm6108` **2.2.2**
  - `morse-micro/mm8108-driver` → `kmod-mm8108` **2.2.3**
- `kmod-morse` is set to `=n` in five board configs, in 1.9 and 1.10 alike: `ekh-bcm2710`, `ekh-bcm2711`, `halowlink2`, `raven` and `venice` (not `ht-hd01-v2`). Corrected in step 23: this said only `ekh-bcm2710` and `venice`. The line has no effect in 1.10, because `kmod-morse` depends on a `morse-fw-*` package and no board selects one, so it can't be selected on any board. It's provided both by morse-feed's `morse_driver` (`MORSE_FEED_SOURCE_VERSION` 1.17.8 / mm8108-2.0.0 at `fc332b0`) and by OpenMANET's `drivers/morse_driver` (Gateworks fork, `1.16.4-gateworks`).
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
| R5 | APK repo setup on the device: `/etc/apk/repositories.d/` config, `/etc/apk/keys/` key, replacing `15_openmanet_custom_feeds` and `openmanet-opkg-key`. | Read the 25.12 base-files and apk packaging; design the replacements (done, 4.12). |
| R6 | APK signing key generation and the CI changes (index generation and signing, `packages-repo/25.12/` layout, secrets). | Read 25.12's key-build handling and apk index generation (done, 4.13). |
| R7 | Sysupgrade from 1.9.x (OPKG, kernel 6.6) to 1.10 (APK, kernel 6.12) keeping config, on every board. | Read 25.12's sysupgrade and keep.d handling, upstream 25.12 upgrade notes, and the image formats per board. |
| R8 | Which packages selected in `boards/*_diffconfig` are missing, renamed or moved (for example to the `video` feed) in 25.12? | Resolve each selected symbol against the v25.12.7 feeds. |
| R9 | Rebuilding OpenMANET/luci on luci `openwrt-25.12` (commit `4574ce50` from v25.12.7). | Diff OpenMANET/luci against upstream luci 24.10 to get the change set to re-apply (done, 4.15). |
| R10 | `patches/<board>/` feed and tree patches still needed in 25.12? On 1.10.0-dev: morse reset, collectd (HaLow buffer, librrd lock, atomic config publish), glib2 libelf, Broadcom HCI UART, videoparser, iperf3 3.19.1, golang GCC 15, wifi-scripts skip HaLow, venice HCIUART_BCM and TIS TPM. | Check each against the v25.12.7 tree and feed pins. |
| R11 | Gateworks `25.12` branch: which commit to pin, and do the venice packages still apply? | Inspect the branch (done, 4.16). |
| R12 | CI workflows: APK publishing, 25.12 paths, raven (not currently in the release matrix). The 25.12 package upload must not overwrite the 24.10 packages (required, 2026-12-20). Its storage is deferred (4.14). | Review `.github/workflows/` (done, 4.14 and 4.17). |
| R13 | Morse Micro end to end: every kernel, mac80211, driver, firmware, userspace and runtime dependency between OpenMANET and Morse Micro, and its status on 25.12. Gateworks' 25.12 Morse integration (GW16167 wiki page and the Gateworks `25.12` feed) as a reference. | Four reviews with file:line evidence: kernel side, userspace packages with 25.12 build tests, runtime integration, and userspace/driver version compatibility. Then one consolidated section. |

## 4. Research results

R1, R2, R3, R4, R8 and R10 are complete. R13 is complete apart from its hardware tests (4.10); its userspace build check is folded in. R7 is complete apart from its hardware tests (4.11). R5 is complete (4.12). R6 is complete (4.13). R9 is complete (4.15). R11 is complete (4.16). R12 is complete (4.14 and 4.17), with its storage part deferred (4.14). Every result below was checked against the v25.12.7 tree, a test application of the patch, or a test build, and the evidence is recorded with it.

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

Most OpenMANET wireless patches carry over. The real porting work is 6 mac80211 patches (now ported and compile-tested, 4.9 and M12), the hostapd S1G/DPP series, and a few script and Makefile conflicts. Each patch was applied to the hash-checked 25.12.7 source, after 25.12.7's own patches, and classed as clean, fuzz, already present or conflict.

| Package (25.12.7 source) | OpenMANET changes | Result | Action |
| --- | --- | --- | --- |
| mac80211 (backports 6.18.67) | 35 patches (36 since AU-3 in step 28) | **15 already upstream**, checked hunk by hunk on the 6.18.67 tree with 25.12.7's own patches (2026-12-19): every added line present and every removed line gone. They are 900-0003 to 900-0019 (13 patches), 904-0001 and 902-00001. Two are there in an improved form: 900-0014 (TIM bitmap) and 900-0015 (a TIM bounds fix). **14 apply:** 900-0020, 900-0021, 901-0001/2/3, 903, 908, 999-0024 and 999-0027 cleanly; mesh-congestion, 999-0008, 999-0009, assoc-timeout and enable_aggr_vo with fuzz, each checked to land in the right place. **6 conflict.** | Drop the 15 (already upstream). Carry the 14. Port the 6, all now done: 900-0022, 900-0023 (4.9), 999-0006, 999-0007 (hunk 1 is upstream in another form, so only hunk 2 is carried; M12), 999-0018 and 999-0025. Two carried patches need 6.18 source fixes: mesh-congestion uses a new drop reason (6.18 removed `RX_DROP_MONITOR`), and 999-0027 (4.5). The whole series (227 patches across all 13 folders (228 since AU-3), in OpenWrt's order) applies with 0 failures. mac80211 and cfg80211 compile with `-Werror`: 0 warnings (bcm2711). Both Morse drivers compile against the result with 0 warnings |
| mt76 (`39c960c3`, 2026-03-19) | 10 patches + mt7915e install hook | 9 clean, 1 fuzz (0010) | Carry; the Makefile hook conflicts only on `PKG_RELEASE` (25.12.7 has 4) |
| hostapd (hostap `ca266cc2`, 2025-08-26) | 14 patches + 6 source/file edits | Applied in build order (rechecked 2026-12-19): **Apply:** 620, 900-0005, 900-0007, 900-0008, 900-0009, 900-0010, 994, 995, Config.in, `build_features.h`, `ap/ubus.c` and `hostapd.uc`. **Fail:** 621, 900-0001/2/3/4/6, 2 Makefile hunks and 1 `ap/ubus.h` hunk. **Gone:** `wpa_supplicant/ubus.c/.h` no longer exist (25.12 uses `ucode.c/.h`). | Port it all (decided 2026-12-19; required by the patch policy). See "hostapd port details" below. Hand-ported and syntax-checked with IEEE80211AH and DPP3 on and off; not yet built in OpenWrt (since built in every board build from step 23 on) |
| wifi-scripts | 5 file edits | Clean: `netifd-wireless.sh`, `wireless/mac80211.sh`, `wifi-detect.uc`. `mac80211.uc`: 1 rejected hunk (2 lines). `hostapd.sh`: 2 rejected hunks and 4 with fuzz, all checked (rechecked 2026-12-19) | Carry all 5 (patch policy). Hand-port `mac80211.uc` (the `realpath` import and `"S1G"` in `bands_order`; its Morse skip is M9) and the 2 `hostapd.sh` hunks. Add the 4.10 M2 edit (don't install the ucode `iwinfo`). With `WIFI_SCRIPTS_UCODE=y` the shell `mac80211.sh` isn't installed, but it is kept for builds without ucode. **Corrected 2026-12-20 (step 25):** carrying the `mac80211.sh` and `hostapd.sh` edits only in the shell files was a mistake. The install step copies `files-ucode/*` over `files/*`, so none of the `mac80211.sh` edits took effect, and the ucode handler doesn't use `hostapd.sh`. `ab5bda9c` ports them to the ucode scripts |
| netifd (`cbb83a18`) | 4 patches + `init.d/network` | All apply | Carry |
| iw (6.17) | `300-event-formatting` | Clean | Carry |
| iwinfo (`fddb8642`) | Fork builds MorseMicro/iwinfo `20baf99c` (ABI 20250326) | Makefile (2 hunks) and `100-multi_radio.patch` (5) conflict | Carry as an openmanet feed override: 25.12's source plus one merged Morse patch, C CLI always installed (4.10 M2 and M4, built and tested). The morse feed has no iwinfo, so `feeds install -f -p morse iwinfo` in `openmanet_setup.sh` does nothing; point it at the openmanet feed |
| uhttpd (`93b05e0b`) | custom-headers patch + config/init | Config and init clean; patch conflicts (1 hunk, the getopt string); upstream has only json_script add-header | Port the patch |

All of these are core OpenWrt packages. OpenMANET's standing preference is to override them from the openmanet feed rather than patch the firmware tree; whether to move them there was left open. The port (2026-12-20) follows the Action column: it carries them in the firmware tree, as 1.9 does, and only iwinfo moves to the openmanet feed (D-M5). Moving others to the feed later is still possible.

**hostapd port details (checked 2026-12-19).** Every OpenMANET hostapd change was checked against v25.12.7. Fixed tree and diffs: `/home/corey/openmanet-1.10-artifacts/hostapd/` (`h2512b-tree.bundle`, the `ported-*.diff` files, the drafts and the apply logs).
- **DPP is now compiled.** 25.12's wpad full variants add `CONFIG_DPP=y CONFIG_DPP2=y` (OpenSSL and mbedtls; 24.10 had neither). So `wpad-openssl` compiles DPP even though `DPP_SUPPORT` is unset, and "dormant" no longer holds for the DPP patches. 900-0001, 0002, 0003 and 0007 also have no `CONFIG_IEEE80211AH` guard, so their `freq_offset` code is in every wpad.
- **620 (DPP ubus notifications).** It applies, but with DPP compiled `dpp_supplicant.c` includes `ubus.h`, which no longer exists for wpa_supplicant, so the build fails.
  - The hostapd half is kept.
  - The wpa_supplicant half moves to 25.12's ucode hooks: a `wpas_ucode_dpp_event()` in `ucode.c/.h`, plus a `dpp_event` handler and a per-interface `dpp_push_button` method in `wpa_supplicant.uc`, which uses the existing `DPP_PUSH_BUTTON` control command.
  - This is drafted and syntax-checked only.
  - Its consumer, Morse's `dpp-handler`, is off on every board (`openmanet_diffconfig` line 96 in 1.9, line 97 in 1.10). The HaLow daemons ship their own ubus code, so they don't depend on it.
- **621 (DPP teardown crash).** The `src/ap/hostapd.c` half is kept. The wpa_supplicant half is not ported, because it reorders a `wpas_ubus` object that 25.12 no longer has. The ucode hook's NULL-checked lookup replaces it. Under the patch policy this half is not functional; its removal was confirmed on 2026-12-20.
- **900-0001 (`nl80211_copy.h`).** Ported to the 6.18.67 kernel's order. Three attributes it added are already upstream, and the as-applied result would have declared one twice. Verified by compiling both headers: long beacon period 339, short beacon 340, primary 2 MHz 345, and `FREQUENCY_ATTR_NO_4/8/16MHZ` 35–37, the same as the kernel.
- **900-0002, 0003, 0004, 0006:** the rejects were hand-ported. Two call sites the original 0003 misses were also fixed: `driver_nl80211.c` around line 10963 (radar/CAC) and `p2p_supplicant.c` 5666 (P2P only). 0004 only touches the hwsim test list.
- **`ap/ubus.h`:** the rejected hunk was ported, plus a new no-ubus stub for `hostapd_ubus_notify_dpp_conf_failed`. wpa_supplicant compiles `dpp_hostapd.o` without ubus, and GCC 14 rejects the implicit declaration.
- **`hostapd.uc`: a 1.9 bug.**
  - OpenMANET's edit calls `hostapd.freq_info(freq, freq_offset, sec_offset, width)` with 4 arguments, but the C function takes `(freq, sec, width)` (fork `utils/ucode.c` 108–112).
  - So `sec` gets the frequency offset and `width` gets the secondary offset, and the real width is lost when an interface starts on a phy that is already running (AP plus STA on one radio) or through `apsta_state`.
  - Fix: call it with 3 arguments. The extra argument never worked, so the policy allows removing it (confirmed 2026-12-20); the S1G guard stays.
  - Not tested on hardware.
- **`wpas_ubus_notify_type`:** not carried. It has no callers in 1.9 (dead code), and its file is gone. Its removal was confirmed on 2026-12-20.
- **Everything else** (900-0005, 0007–0010, 994, 995, Config.in, `build_features.h`, `ap/ubus.c`, Makefile) carries or was hand-ported.
  - The Makefile port keeps `CONFIG_IEEE80211AH` and the DPP switches.
  - With 25.12's variants, `DPP_SUPPORT=n` can no longer turn DPP off in the full variants.
- **900-0007: an inverted check, fixed at port time (2026-12-20).** It clears the 8 and 16 MHz widths when a channel reports `NL80211_FREQUENCY_ATTR_8MHZ` or `_16MHZ`, which mean the width is allowed; for 4 MHz it correctly tests `NO_4MHZ`. The 6.18.67 kernel sends only `NO_4MHZ`, `NO_8MHZ` and `NO_16MHZ` (`net/wireless/nl80211.c` 1381–1387), so the `NO_8MHZ` and `NO_16MHZ` limits were ignored. The carried patch now tests `NO_8MHZ` and `NO_16MHZ`, with a note in its header. 1.9 has the same bug, and so does Morse's newer series.
- **Morse has a newer version of the 900 series (found 2026-12-20).** 1.9 carries the series that Morse added to its OpenWrt 24.10 trees on 2026-01-14 (MorseMicro/openwrt `e875bc69`). On 2026-07-06 Morse replaced it in `mm/v24.10.5` and `mm/v24.10.8` with the version it submitted upstream as an RFC (`fdb501d0`, 9 patches). It also added `901-0001-AP-fix-assoc-response-length-for-s1g-APs`. Morse's other new patch (995, a Qualcomm SAE fix) is already in hostap `ca266cc2`. Upstream hostap (`fbc45eba3`, 2026-12-19) has no S1G series. The port carries 1.9's series, as the plan says. Whether to move to Morse's newer series is a question for the user.
- **Morse userspace and the 6.18 kernel agree.** Compiling every nl80211 value in hostapd_s1g 2.2.3's `nl80211_copy.h` (1,583 names) and morsecli 2.2.3's (1,592) gives the same numbers as the 6.18.67 kernel for every shared name, apart from one `__LAST` sentinel.
- **Not verified:**
  - a full OpenWrt build of hostapd/wpad on 25.12 (only host syntax checks; since done in every board build from step 23 on);
  - the ucode files at run time;
  - whether anyone uses DPP on non-HaLow radios.


### 4.3 R2: kernel patches on 6.12.122

Every OpenMANET kernel patch has a working 6.12 form: 8 carry over, 1 is replaced by Morse Micro's own 6.12 version, and 1 is dropped because 6.12 already has the driver. The test rebuilt OpenWrt's patch order from `include/quilt.mk` on linux-6.12.122 (SHA-256 checked): generic files, backport-6.12, pending-6.12, hack-6.12, then platform files and patches-6.12. Stock 25.12.7 alone applies with 0 failures. With the proposed OpenMANET set in exact build order, all patches apply with 0 failures: generic, bcm27xx 890, ramips 50, imx 11.

| Patch | Result on 6.12.122 | Action |
| --- | --- | --- |
| bcm27xx 991-0001 sdio, 991-0003 spi, 991-0004 raven overlays | Clean | Carry |
| bcm27xx 991-0005 HAT gpio-line-names (WM1302) | Clean | Carry; no rebase needed |
| bcm27xx 991-dt-overlays-build-morse-overlays | Clean | Carry |
| bcm27xx 992-0001 board_name/model into userspace | Fuzz 1 | Carry; refresh with quilt |
| bcm27xx 991-0007 SPI CS pin on init | Conflict: 6.12 moved the code into `spi_toggle_csgpiod()` with `chip_select[0]` | Replace with MorseMicro/rpi-linux commit `000a77f50668` (branch `mm/rpi-6.12.21/mm6108-2.2.x`; same `spi.c` on mm8108-2.2.x), same author and date as the 6.6 patch; applies at `-F0` with line offsets only |
| ramips 831 mtk-mmc non-removable SDIO | Clean. Stock 25.12 adds its own `831-01` to `831-03`, which patch the mainline `mtk-sd.c` (`kmod-mmc-mtk`); OpenMANET's 831 patches the old `mtk-mmc` driver that `kmod-sdhci-mt7620` builds, and sorts after them (checked during step 13) | Carry |
| ramips 851 leds-pwm-multicolor default intensity | Clean | Carry |
| ramips 850 GPIO PWM driver | Conflict: a 6.6 backport of upstream `7f61257cd6e1` (v6.11), native in 6.12 with the same `pwm-gpio` compatible and `PWM_GPIO` symbol. Stock 25.12's own `850-awake-rt305x-dwc2-controller.patch` is unrelated | Drop |
| generic pending 981 devcoredump selectable | Clean, applied in order before hack 904 | Carry as pending-6.12 |
| generic hack 904 debloat_dma_buf (OpenMANET removes the `heaps/Makefile` section for the Pi camera stack) | 25.12.7's section is byte-identical, so the same edit applies | Carry the edit |

The Morse driver guards its use of the 991-0007 flag with `#ifdef SPI_CONTROLLER_ENABLE_CS_GPIOD` and only emits a `#warning` when it is missing. Without the patch the SPI builds would compile but lose chip-select sequencing, so the replacement is required.

### 4.4 R2: kernel configs, kmods, device trees and image recipes

The board-level changes port with four real fixes: the Pi camera module must follow a driver rename, and three OpenMANET kmods duplicate packages 25.12.7 now ships. Each symbol was looked up in the patched 6.12 trees' Kconfig files, and each file delta was applied to its 25.12.7 version.

| Area | Finding | Action |
| --- | --- | --- |
| Pi camera unicam driver | In 6.12 the downstream driver is `CONFIG_VIDEO_BCM2835_UNICAM_LEGACY` (`bcm2835-unicam-legacy.ko`). It binds `brcm,bcm2835-unicam`, the compatible of `csi0` and `csi1` in `bcm283x.dtsi`, and `brcm,bcm2835-unicam-legacy`, which the 18 camera overlays set on `csi1` when `media-controller=0` (corrected during step 12: the overlays don't use `brcm,bcm2835-unicam`). `CONFIG_VIDEO_BCM2835_UNICAM` is now the mainline driver, which binds only `brcm,bcm2835-unicam-upstream`. Same driver code, same `unicam` model name | Point kmod-camera-bcm2835-unicam at the legacy symbol, file and module name |
| `kmod-i2c-mux-pinctrl` (OpenMANET `i2c.mk`) | 25.12.7 defines it with the same module and priority; its `@PINCTRL_SUPPORT @USES_DEVICETREE` are met on bcm2710/bcm2711 | Drop OpenMANET's copy |
| `kmod-pwm-gpio` (OpenMANET `pwm.mk`) | 25.12.7's `kmod-gpio-pwm` ships the same `pwm-gpio.ko`; nothing selects OpenMANET's package | Drop `pwm.mk` |
| Other OpenMANET kmods | leds-pwm-multicolor, video-cci, video-dw9807-vcm, sensors imx477/imx219/ov5647/imx708: none exist in 25.12.7; all symbols and sources exist in 6.12. `generic video.mk` conflicts only on moved context | Carry |
| Kernel config deltas | All carry, except: `VIDEO_ST_VGXY61` is renamed `VIDEO_VGXY61`; `PWM_SYSFS` is gone (part of PWM core). The eight `PSTORE_*_COMPRESS` lines were already absent in 6.6.138, so they are dead today | Write as config-6.12; drop dead lines |
| ramips device trees | halowlink2 and HT-HD01-V2 compile on 25.12.7's dtsi. Their warnings (`mm6108_sdio@0` reg format) are identical on 24.10. Upstream adds always-on USB regulators (mt7621) and a PCIe perst pinctrl (mt7628) | Fix the warnings: add `#address-cells = <1>` and `#size-cells = <0>` to `&sdhci` (changed during step 13; was "No change"). No runtime change: the MMC core reads the child's `reg` itself, and the Morse driver reads only its compatible and GPIOs |
| Pi overlays | mm610x-spi, mm810x-spi, mm_wlan, raven and sysinfo compile on 6.12; all 15 overlays named in the ekh01 distroconfig files exist (corrected in step 31, KT-4: it said 14) | No change |
| Image recipes | All referenced kmods, image steps, `Device/rpi-3`/`rpi-4` and firmware blobs exist. Gateworks venice is byte-identical to 24.10. The mt7621 and mt76x8 additions apply (one with fuzz) | Carry |
| halowlink2 image size | The 1.8.0 sysupgrade image is 32,375,608 bytes against a 32128k limit, about 511 KiB of headroom | Measure in the build phase |
| Small conflicts | bcm27xx `Makefile` CI filter, `version.mk`, banner, mac80211 and mt76 `PKG_RELEASE`: context only | Re-apply by hand |
| `rpi-firmware-nonfree` | No 25.12.7 package installs the same files; source commit still reachable | Carry |

`include/version.mk`'s `VERSION_REPO_CUSTOM` and the `%p` token have no Kconfig symbol and only feed the OPKG feed list, so they are dormant. R5 found no use for them (4.12), so they don't carry over to APK.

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
| openmanet | morsecli, hostapd_s1g, wpa_supplicant_s1g, libwpa_client_s1g, smart_manager (`mm8108-2.0.0`, moving to `mm8108-2.2.3` under D-M3) | all 6 | `2.2.3`, tag kept in `PKG_SOURCE_VERSION` |
| openmanet | libcamera, libcamera-utils (`v0.1.0`) | bcm27xx boards | `0.1.0` |
| openmanet | camera-onvif-server (`v_0_7`) | bcm27xx boards | `0.7` |
| openmanet | kmod-morse (`1.16.4-gateworks`) | none (`=n` where set) | `1.16.4` |
| morse | morse-regdb (`v2.15.0`, from `PKG_VERSION:=$(PKG_SOURCE_VERSION)`) | all 6 | `2.15.0` |
| morse | morse-board-config, morse-board-config-hotplug-model (`mm8108-2.2.3`, from `include/morse_version.mk`) | all 6 | `2.2.3` (`2.2.2` for the mm6108 variant) |
| morse | morse-dppd, morse-fw (`mm8108-2.2.3`), morse-wavemon (`0~0.9.5-4`), mt7603e-txpat-apx (`v1.1`), -artini and -halowlink2 (`v1.0`) | none | Fix if they're ever selected |

- MorseMicro has no branch with APK-valid versions. `main` (`c6d0267`) and `3.3-dev` (`main` plus 7 commits) use the same forms, so OpenMANET has to carry the morse fixes. Decided 2026-12-19: carry them as patches applied to morse-feed (section 1).
- Where a package uses the default source name (`PKG_SOURCE_SUBDIR ?= $(PKG_NAME)-$(PKG_VERSION)` in `include/download.mk`), changing `PKG_VERSION` changes the tarball, so its `PKG_MIRROR_HASH` must be regenerated.
- **The form to use (Verified by build, 2026-12-19, 4.10 U1):**
  - set a numeric `PKG_VERSION` and keep the tag in `PKG_SOURCE_VERSION`;
  - set `PKG_SOURCE_SUBDIR`, `PKG_SOURCE` and `PKG_BUILD_DIR` from `PKG_SOURCE_VERSION`, so the tarball name doesn't change and the existing `PKG_MIRROR_HASH` stays valid;
  - set `MORSE_VERSION` / `MORSECTRL_VERSION_STRING` to `PKG_SOURCE_VERSION`, so the version strings inside the binaries don't change.

  Unfixed, `morsecli` fails at `apk mkpkg` with exit 99. Fixed, morsecli, hostapd_s1g, wpa_supplicant_s1g, smart-manager, libcamera, morse-regdb and mm-board-config all built with their original hashes on ekh-bcm2711.

  Corrected during the port (step 22): three packages still need a new hash. `kmod-morse` uses the default source name, so its tarball is now `morse_driver-1.16.4.tar.zst` (hash `f031161e…`; still Gateworks commit `dec5bc21`, with the same tree). `wpa_supplicant_s1g`'s tarball has its own name, and morse-feed has no hash for it (hash `ae9e3f16…`; two downloads gave the same tarball). `camera-onvif-server`'s old hash was already wrong (U8).
- These look invalid in `.packageinfo` but aren't errors, because the build fills them in: kmods (`<LINUX_VERSION>-r`), toolchain libraries (`<LIBC_VERSION>`) and LuCI packages (`x`). luci.mk's `findrev` yields `yy.jjj.sssss~hash` inside git or `0.yymmdd.sssss` outside it; both pass. No OpenMANET LuCI package sets its own `PKG_VERSION`.

### 4.7 R10: per-board patches

Three of the per-board patches can go, because 25.12 already contains them. The rest carry, three with small retargets. Each was applied to the v25.12.7 tree or the pinned feed with `patch -N -p1`, as `openmanet_setup.sh` does.

| Patch (boards) | Result on 25.12 | Action |
| --- | --- | --- |
| 0001 add_videoparser_plugin_bad (ekh-bcm2711, raven) | gst1-plugins-bad 1.26.4 already builds `videoparsersbad` with `codecparsers` (Makefile lines 156 and 434) | Drop |
| 0003 iperf3 3.19.1 (ekh-bcm2711, raven) | The packages feed ships iperf3 3.22 | Drop |
| 0005 golang GCC 15 host fix (ekh-bcm2711, raven) | `golang-bootstrap/Makefile` line 282 already builds go1.4 with `-std=gnu17` | Drop |
| 0002 / 004 collectd HaLow buffer, 0010 librrd lock, 0011 atomic config publish | 25.12 ships collectd 5.12.3 with `PKG_RELEASE` 1. Patches 951 and 952 and the init hunk apply; only the `PKG_RELEASE` hunks fail | Carry; regenerate `PKG_RELEASE` as 1 → 2 |
| 0007 Broadcom HCI UART (bcm27xx boards), venice 0001 HCIUART_BCM | 25.12 splits `kmod-bluetooth`: `kmod-hci-uart` and `kmod-btusb` are now separate packages in `bluetooth.mk`. The retargeted patch applies, its Kconfig symbols exist in 6.12.122, and no other kmod ships `btbcm.ko` | Retarget to `KernelPackage/hci-uart`. Add `kmod-hci-uart` and `kmod-btusb` to kitchensink, and request both =y on ekh-bcm2711 and ekh-bcm2710, which had both modules in their images through `kmod-bluetooth` (added during the port, step 20) |
| 0001 bcm27xx-disable-generic-morse-reset (morse-bundle) | morse-feed `main` moved the context line from `morse.sh` to `morse-hostname.sh` (`7f8c515`). `chipreset.sh` still unbinds the first `mmc_host` it finds | Retarget the context line; it then applies to `main` |
| 0001 wifi-scripts skip Morse HaLow (halowlink2, ht-hd01-v2) | After OpenMANET's core `mac80211.uc` edit is ported (`bands_order` is now `["60G","6G","5G","2G","S1G"]`), the board patch still applies, at offset 6. It adds a second Morse skip (`DRIVER=morse` in `uevent`) next to the core edit's driver-path skip | Carry both, the core edit and the board patch. The board patch overlaps the core edit, but it is custom and not upstream, so the patch policy keeps it |
| 0006 glib2 disable implicit libelf; venice 0003 TIS TPM | Clean | Carry. 0006 is now on all six boards, since all six select libelf and build glib2 (step 24) |
| 0008 glib2 disable implicit sysprof (new, all six boards) | GLib's `sysprof` feature is `auto`: meson clones the sysprof subproject from gitlab.gnome.org during the build and enables it only if libunwind is already staged | Add (step 24) |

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
- **`39b6e32`:** it makes `iwinfo=y` on every board.
  - On stock 25.12 that package is empty, so on its own it does nothing. The earlier claim here, that it restored the command, was wrong.
  - With M2 the package holds the C command again, and `39b6e32` is what puts it in every image. Without it `iwinfo` stays `m`, because 25.12's `kmod-cfg80211` no longer selects it. Keep it (D-M2).

**Fixes 1 and 2 are committed** (approved 2026-12-19) on OpenMANET/packages `1.10.0-dev`, local only: `0eb1bd7`, `39b6e32` and `bbf6fcd`.
- *Check:* six-board `make defconfig` with the packages branch before (`e387cea`) and after (`bbf6fcd`), each after deleting the test tree's `tmp/` so every Makefile is rescanned.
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
| `kmod-hwmon-pwmfan` (ht-hd01-v2) | 25.12 adds `@PWM_SUPPORT`, which a target gets from its `pwm` feature, set when its kernel config has `CONFIG_PWM` (`include/target.mk`). mt76x8 has no `CONFIG_PWM`; nothing in OpenMANET uses pwm-fan. Corrected during the port (step 20): halowlink2 keeps the package, because step 13's mt7621 config sets `CONFIG_PWM=y` | Set `kmod-hwmon-pwmfan=n` on ht-hd01-v2 |
| `luci-app-opkg` (all) | Replaced by APK and `luci-app-package-manager` | Replace the request with `luci-app-package-manager` (4.12 A3, D-A4) |
| `luci-lib-docker` (bcm27xx, venice) | Removed; 25.12's `luci-app-dockerman` no longer uses it | Remove the request |
| `docker` (halowlink2, ht-hd01-v2) | docker 29.6.1 filters `mips*` out of its architectures; 24.10's 27.3.1 allowed them | Accept: no docker on the MIPS boards |
| `ZRAM_DEF_COMP_LZORLE` (venice) | Renamed `KERNEL_ZRAM_DEF_COMP_LZORLE`; already the default | Rename the line |
| `libmbedtls=n` (all) | APK uses mbedtls (`apk-mbedtls`) | Expected |

`kmod-asn1-encoder` also drops out, harmlessly: `kmod-tpm` no longer depends on it. `brcmfmac-firmware-43430b0-sdio` comes from the fork's `rpi-firmware-nonfree`, already marked Carry (4.4).

**4. The Python aiohttp stack needs repackaging.**
- **What's missing:** 25.12 ships Python 3.13.18 (24.10: 3.11.14). openwrt/packages commit `6b370bd511` ("treewide: remove Home Assistant dependencies", 2025-12-30) removed python-aiohttp 3.9.3, multidict and yarl.
- **Who needs it:** only `adsbtocot`, which is `=m` in `boards/common/openmanet_diffconfig` and so is a repository package, not part of any image. **Corrected 2026-12-22 (step 31, OF-B):** while the upstream feeds are tagged `@openwrt` (D-A2 (b)) it can't be installed, because its upstream dependencies are masked (5.2, OF-A). adsbcot 9.0.1 imports aiohttp at the top of `classes.py`. pytak 7.6.1 lists aiohttp only as an optional extra and imports it lazily.
- **Build test:** the 24.10 recipes don't build on 25.12.
  - They first need `PKG_BUILD_DEPENDS:=python-setuptools/host`, because Python 3.12 and later stopped bundling setuptools.
  - Even then, multidict 6.0.4's C extension fails against 3.13: `_PyArg_ParseStackAndKeywords`, `Py_TRASHCAN_SAFE_BEGIN` and `Py_TRASHCAN_SAFE_END` are gone.
- **What a current stack takes:**
  - 5 new packages: aiohttp 3.14.5, multidict 7.3.0, yarl 1.25.1, propcache 0.5.4 and aiohappyeyeballs 2.7.1. PyPI shows CPython 3.13 wheels for the first four; aiohappyeyeballs is pure Python.
  - 1 upgrade: aiosignal to 1.4.0 (25.12 has 1.3.1).
- **Decision needed:** package that stack in the OpenMANET feed and build-test it, or set `adsbtocot=n` for 1.10 and drop pytak's hard `+python3-aiohttp`.
- **Done in the port (step 22, packages `0a49689`):** all six packages build on 25.12. Corrected: OpenMANET's `aiscot` recipe also declares `+python3-aiohttp`, but `aiscot` is `=n` on every board. propcache 0.5.4 is built as pure Python, because its C extension needs Cython 3.2.0 or later and 25.12 has 3.1.5 (propcache 0.4.1 would build its C extension with 3.1.5).
- `python3-cgi`, `python3-cgitb` and `python3-distutils` are gone from the 3.12/3.13 standard library; no OpenMANET package uses them.

### 4.9 900-0022 and 900-0023: how they are ported

**Decision.** The patch policy of 2026-12-19 keeps them: they are custom Morse patches that are not upstream. Both are ported, and the port was compile-tested on 2026-12-19. An earlier draft proposed dropping them; that is withdrawn.

**What they are.** Morse Micro (Ria Thomas) posted them to linux-wireless on 2025-12-09 as `[PATCH wireless-next v2 1/3]` and `2/3`.
- **0022** (cfg80211) adds the nl80211 command `NL80211_CMD_SET_S1G_RI` with the attribute `NL80211_ATTR_S1G_RI_FRAME_TYPE`. A program can use it to choose the Response Indication: the immediate response (Block Ack, NDP or none) that an S1G station announces after sending certain frames.
- **0023** (mac80211) stores that choice and passes it to the driver as `BSS_CHANGED_S1G_RI`. It also adds `IEEE80211_S1G_RI_{NO,NDP,NORMAL,LONG}_RESPONSE`, following IEEE 802.11-2024 Table 10-7.

**Why they can't be applied as written.**
- On 6.18.67, 0022 fails 6 of its 11 hunks and 0023 fails 2 of 9.
- 0022 inserts its command after `NL80211_CMD_SET_TID_TO_LINK_MAPPING` and its attribute after `NL80211_ATTR_S1G_PRIMARY_2MHZ`. In 6.18.67, 7 newer commands and 12 newer attributes follow those points, and inserting there would renumber them all. That would break iw, hostapd and wpa_supplicant built against the standard header.

**The port** (files in `/home/corey/openmanet-1.10-artifacts/mac80211/ported/`, with the full series order in `series/subsys.order`; each was made from a real tree diff and applies with no fuzz):
- **0022:**
  - `NL80211_CMD_SET_S1G_RI` is appended as the last command: value **163**, after `NAN_SCHED_UPDATE_DONE` (162).
  - `NL80211_ATTR_S1G_RI_FRAME_TYPE` is appended as the last attribute: value **358**, after `NAN_SCHED_UPDATE_SUCCESS` (357).
  - The cfg80211 op, the nl80211 policy, handler and generic-netlink op, `rdev_set_s1g_ri` and its trace event are re-placed for 6.18.
  - The original author, subject and sign-off are kept, plus an OpenMANET port note.
- **0023:**
  - `enum ieee80211_s1g_ri` goes in 6.18's split header `include/linux/ieee80211-s1g.h`.
  - `BSS_CHANGED_S1G_RI` is `BIT_ULL(36)`, the next free bit after `TPE` (35).
  - It also adds `s1g_ri` in `bss_conf`, `ieee80211_set_s1g_ri`, the link default (`NDP_RESPONSE`) and the reconfig flag.
- **Checks:**
  - a host compile of every nl80211 enumerator shows only the two new values and the `MAX` sentinels changed;
  - no collisions in the new bits and values;
  - the full series applies with 0 failures;
  - `mac80211.ko` and `cfg80211.ko` compile with `-Werror` and 0 warnings, and contain `nl80211_set_s1g_ri` and `ieee80211_set_s1g_ri`.

**Nothing uses them yet.**
- *Search:* `S1G_RI`, `s1g_ri` and `BSS_CHANGED_S1G_RI` across:
  - the Morse drivers: mm6108 2.2.2, mm8108 2.2.3, and MorseMicro `morse_driver` `main` (mm6108-2.3.0, 2026-12-15);
  - Morse userspace: MorseMicro `hostap` `mm8108-2.0.0` and `mm8108-2.2.3` (hostapd_s1g and wpa_supplicant_s1g) and `main`, `morse_cli` `mm8108-2.0.0`, `mm8108-2.2.3` and `main`, and `smart_manager` `mm8108-2.0.0` and `mm8108-2.2.3`;
  - the feeds: morse-feed `main`, OpenMANET/packages and the Gateworks `25.12` feed;
  - the fork's own core edits outside these two patches.
- *Result:* zero code uses them. Only copies of `nl80211.h` define them; MorseMicro iwinfo's copy, for example, has the 1.9 numbers (command 156, attribute 337).
- So the port changes nothing in how HaLow runs today, and the numbering change harms nothing.

**Caveats.**
- They aren't upstream: mainline `nl80211.h` (torvalds `master`, checked 2026-12-19) has neither identifier.
- Values 163 and 358 are private to OpenMANET. A future upstream command or attribute will take the same numbers, so re-check them at every backports bump, and take the upstream version if the series is merged.
- The 1.9 numbers for three other S1G attributes also differ from 6.18.67 (long beacon period, short beacon and primary 2 MHz: 334/335/336 then, 339/340/345 now). Nothing in OpenMANET depends on the 1.9 numbers at run time as far as the search shows.
- Optional clean-up: refresh the `api/nl80211.h` copy in the merged iwinfo patch (D-M5) to the 6.18.67 + port numbers.

### 4.10 R13: Morse Micro on 25.12

**Summary.** Morse Micro HaLow can keep working on 25.12, but not with a straight port. Ten fixes are needed beyond the patch carry in 4.2 and 4.3 (M1, M2, M4, M5, M7, M8, M10, M11, M15 and M18), and an eleventh (M6) if the hardware test shows setup close to the 30 s limit:
- M1 breaks the image build on four images (raven, halowlink2, venice and ekh-bcm2711's MM8108 USB image). M4 breaks the rpcd build with 1.9's iwinfo, or loses S1G with stock iwinfo.
- M2, M5, M7, M8, M10 and M11 break or degrade a Morse feature at run time. M18 can lose first-boot radio defaults, the board BCF among them, after a fresh install.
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
| Userspace | `hostapd_s1g`, `wpa_supplicant_s1g`, `morsecli`, `smart-manager` (openmanet recipes; mm8108-2.0.0, moving to mm8108-2.2.3 under D-M3) | AP, STA, mesh, the chip CLI, channel management |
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
| M1 | `mm8108-firmware` and `morse-board-config` both install `bcf_mm8108_m20_us.bin` and `bcf_boardtype_0808.bin` | **Image build fails** on raven, halowlink2, venice and ekh-bcm2711's `bcm2711_mm8108-usb` image (its `DEVICE_PACKAGES` add `mm8108-firmware`, bcm27xx `image/Makefile` line 326): `apk` refuses ("trying to overwrite … owned by mm8108-firmware") | Verified: the 24.10 BCF set (mm8108-2.0.0) has 22 files and neither of these; the 2.2.3 set has 24 including both; bytes identical (sha256 `84834f88…`); conflict reproduced in a real `apk add`. D-M1's condition (every device keeps its calibration file) checked per device below | Drop the two install lines from `mm8108-firmware`, add `+morse-board-config` to its `DEPENDS` (keep it: venice's `target_diffconfig` line 27 sets morse-board-config `=n`, and only `openmanet-morse-stack`'s select overrides that) (step 20's `67debfd5` removed that line; the dependency stays, and venice has `morse-board-config=y`. Corrected in step 31, MOR-6), bump `PKG_RELEASE` | packages |
| M2 | The 25.12 `iwinfo` command is a ucode script. It lacks the `nl80211 path`, `phyname path=` and `dot11ah` forms OpenMANET uses, and it fails on the Morse interface (M3; 4.8 item 2) | New installs record the radio by MAC, not path; `15-morse-wifi-re-enable` then can't bring HaLow back after a USB replug or chip reset; meshvisualizer falls back to wiphy 0 (correct only if Morse is phy0); the Pi setup AP and `mm_dumps.sh` lose the phy; openmanetd's Wi-Fi status falls back to `iw dev` | Verified: fix built and tested | The iwinfo package installs the C CLI whatever `WIFI_SCRIPTS_UCODE` is. wifi-scripts stops installing `/usr/bin/iwinfo` and `iwinfo.uc`. Keep `39b6e32` | packages override + 2-line core edit (D-M6) |
| M3 | 25.12 `iwinfo.uc` line 334 reads `bands['S1G'].modes` with no null check; the Morse phy has only a 5G band | `iwinfo` and `iwinfo wlh0 info` would error out | Verified (source) | None: M2 removes `iwinfo.uc` (Verified: the rebuilt wifi-scripts package has neither file) | — |
| M4 | libiwinfo: upstream `fddb8642` has no S1G (`ah`) support; MorseMicro/iwinfo `20baf99c` (used on 24.10) lacks the `he_chan_info`/`eht_chan_info` fields 25.12 rpcd reads (`iwinfo.c` 440-455) | Upstream: LuCI shows HaLow as a 5 GHz 11n/ac radio and the Morse LuCI pages can't find it. Fork: **rpcd does not compile** | Verified: merged source built; every libiwinfo user builds against it | Merge `20baf99c` into `fddb8642` (7 conflict blocks resolved, 2 Morse bugs fixed). Carry it as one patch, with 1.9's Morse-adapted `100-multi_radio.patch` and ABI `20261219` | packages override (D-M5) |
| M5 | 25.12 netifd numbers interfaces `01`, `02`, … (`wireless-device.uc:119`); 24.10 used `0`, `1` | netifd-morse `morse.sh:1006` treats the first AP as a secondary BSS, so RAW is never configured when the first interface is an AP (corrected in step 31, MOR-11) | Verified (both sources) | Pick primary with a "first AP seen" flag instead of comparing the key to `0` | packages |
| M6 | 25.12 netifd stops a wireless handler after 30 s (`wireless-device.uc:13`), then tears down and retries; 24.10 had no limit | Morse setup can reload the module (`sleep 5`), load firmware and start daemons; if it runs past 30 s it is stopped and retried, at most 4 times in all, and not after it has reported the radio up (corrected in step 31, MOR-12) | Verified that the limit exists; setup time not measured | Measure setup time on each board; if close, move the module reload out of setup | hardware test |
| M7 | `94_openmanet_setup_wifi` looks for `disabled=1` on the wifi-device; 25.12 `mac80211.uc` puts `disabled` on the wifi-iface (line 115) | The OpenMANETSetup onboarding AP is never created on ekh-bcm2711 and ekh-bcm2710 | Verified (both sources) | Test `wireless.default_<radio>.disabled`. Its `iwinfo nl80211 phyname path=` call works again with M2. Corrected during the port (step 22): the script must also set the renamed interface's `disabled` to 0, or the onboarding AP is set up but stays off (packages `6dddda2`) | packages |
| M8 | Morse LuCI (ekhwizards) needs `halow.js`, which only the OpenMANET/luci fork has | HaLow LuCI pages missing until the fork is rebuilt for 25.12 | Reported | R9, 4.15 (D-L1, D-L2) | luci fork |
| M9 | OpenMANET's `mac80211.uc` Morse skip | Without it, `/sbin/wifi config` writes a second, enabled `type=mac80211 band=5g` radio on the Morse phy, because the driver reports 5 GHz and `mac80211.uc` runs before `detect_morse` | Verified (driver band; fork's skip at `mac80211.uc` lines 35-38) | Carry (already planned in 4.2); it must not be dropped | core patch |
| M10 | Morse userspace is mm8108-2.0.0 but the drivers are 2.2.x and morse-regdb is v2.15.0 | Channel maps disagree for KR, SG and JP 850 MHz: wrong channel or wrong frequency (KR ch1: hostapd 2.0.0 HT132, driver 2.2.3 HT36 at 917.5 MHz). US, AU, NZ, CA, IN and BR agree | Verified for KR and the regdb rows; other countries Reported | Move `hostapd_s1g`, `wpa_supplicant_s1g`, `morsecli` and `smart-manager` to mm8108-2.2.3, Morse's matched set. Keep OpenMANET's own recipes (their `+kmod-mac80211` dependency and the split hostapd/wpa_supplicant recipes are custom). Use morse-feed `main`'s `mm81x/src` and 15 `mm81x` patches, plus OpenMANET 950; every other OpenMANET hostap patch is already in that set (see "Morse userspace patches on 2.2.3" below). Verified 2026-12-19 by dry run | packages |
| M11 | EU/GB 2 MHz channels 2 (864 MHz) and 6 (866 MHz) are gone in the 2.2.x drivers and regdb v2.15.0 | A node upgraded with such a config can't find regulatory data and its HaLow interface stays down | Verified (regdb v2.7.0 has both rows, v2.15.0 has neither) | A uci-defaults migration moving EU/GB 2 MHz ch2/ch6 to a valid channel or `auto`, plus a release note. The same migration must map country `FL` to `LI`: regdb v2.15.0 drops `FL` (a wrong code for Liechtenstein, 7 rows in v2.7.0) and adds `LI` (5 rows) (Verified, U). The sysupgrade research (4.11 S7) found more lost combinations, and Morse's own `99-migrate-eu-channels`; widening M11 was approved on 2026-12-20 (D-S5) | packages |
| M12 | mac80211 patches Morse uses: 999-0025 (`IEEE80211_CHAN_IGNORE`), 999-0006 and 999-0007 (S1G ECSA timing), 999-0018 (NDP block ack) | Without 0025, hostapd can pick channels the firmware rejects. Without 0006/0007, channel switches go early or late when `dtim_period > 1`. Without 0018 the driver rewrites the frames itself (works) | Verified 2026-12-19: ported, the series applies, and mac80211 and both drivers compile with 0 warnings (the drivers see `HAS_IEEE80211_CHAN_IGNORE` and `MORSE_MAC80211_S1G_FEATURE_NDP_BLOCKACK`). Run time not tested | Port all four, done: **0025:** `BIT(31)`, which is free. **0006:** the same one-line change; only its context moved. **0018:** +/- lines unchanged; the NDP action codes 128–130 move to 6.18's `ieee80211-ht.h`. **0007, hunk 2 only** (short beacons don't count down the channel switch). **0007, hunk 1 is not carried:** it stopped a warning when the countdown went from 1 to 0, and 6.18.67 rewrote that function (`tx.c` 5378–5399). At 1 it now logs once and returns 0 without decrementing, so there is no warning to stop. A literal port would never run, and the Morse drivers' "countdown complete" check (`== 1`) matches 6.18's behaviour. This is "already upstream" under the patch policy (confirmed 2026-12-20). Rebuild the drivers with them | core patch |
| M13 | 902-00001 (`S1G_NO_PRIMARY`) | None: already in 6.18.67 | Verified | Drop (4.2 corrected) | — |
| M14 | Kernel options the driver packages need: `DEV_COREDUMP` (selectable only with generic 981), CRC7, SDIO, SPI on MM6108 boards | Without them the driver packages can't build or load | Reported; only bcm2711 was built | Carry generic 981; build all five targets | core patch |
| M15 | OpenMANET has two recipes (`morsecli`, `morse_cli`) that both install `/sbin/morse_cli` | None today: every board selects only `morsecli`. Installing both would fail under APK | Verified (board configs, both Makefiles) | Keep both recipes (patch policy); never select both in one image | — |
| M16 | HS2.0 helper functions were removed from 25.12 `hostapd.sh` | Only matters with `hs20=1` | Reported. **Checked 2026-12-21 (step 27):** HS2.0 on a HaLow AP did not work on 1.9 either. With `hs20=1`, `morse_overrides.sh` always writes `osen=`, and neither 1.9's `hostapd_s1g` (mm8108-2.0.0) nor 1.10's (mm8108-2.2.3) parses `osen`, `osu_*`, `operator_icon` or `hs20_icon`; one unknown item makes it reject the whole config | None: restoring the helpers would not make it work, and there is no 1.9 behaviour to keep | — |
| M17 | OpenMANET's S1G edits to the shell `mac80211.sh`, `netifd-wireless.sh` and `hostapd.sh` | Little at run time on 25.12: the shell `mac80211.sh` isn't installed when `WIFI_SCRIPTS_UCODE=y`; `netifd-wireless.sh` and `hostapd.sh` are still installed, and netifd-morse sources both (`morse.sh` 3–4); netifd-morse writes `sae_pwe`, `dpp_configurator_connectivity` and the per-BSS `beacon_int` itself, through its own `set_bss_options` and `add_network` overrides, so most of the `hostapd.sh` edits aren't reached. The one edit it still reaches removes the device-level `beacon_int` from `hostapd_prepare_device_config`. Without it, hostapd_s1g gets an extra device-level `beacon_int=100`, and the per-BSS value overrides it | Verified 2026-12-19 (source); the run-time effect was judged by reading the code only. **Corrected 2026-12-20 (step 25):** the run-time judgement was wrong for mac80211 radios. The shell `mac80211.sh` isn't installed, so none of its S1G and DPP edits took effect, and the ucode handler doesn't use `hostapd.sh`. `ab5bda9c` ports them to the ucode scripts | Carry all of them (patch policy): they apply, with 2 `hostapd.sh` hunks hand-ported (4.2). (Corrects the earlier "drop at port time" and "the ucode handler replaces them") | core edit |
| M18 | 25.12 changed the boot order. In 1.9 (and upstream 24.10) `/etc/init.d/boot` runs `kmodloader`, then `wifi config`, then the uci-defaults. In 25.12 (`boot` lines 46–52) it runs `wifi config` first, then `kmodloader`, then the uci-defaults. Radios whose driver `kmodloader` loads (Morse, mt76, brcmfmac) are then added only by the `10-wifi-detect` hotplug, which runs on its own schedule | On a fresh install or factory reset, the uci-defaults that edit `wifi-device` sections may run before those sections exist. They then change nothing, exit 0, and are deleted. Affected: `94_openmanet_setup_wifi`, `97_2g_radio_defaults`, `98-disable-duplicate-morse-wifi`, `99_morse_radio_defaults`, `99_halowlink2_defaults`, `99_ht-hd01-v2_defaults`, and Morse's own `95-morse-wireless-defaults` (morse-bundle, in every image through `openmanet-morse-stack`). The worst case is MM6108 (ekh-bcm2711/2710 SPI and SDIO, ht-hd01-v2): no board BCF, and no `enable_ext_xtal_init` in UCI, which netifd-morse's modules.d rewrite then drops. Sysupgrade with config kept is not affected | Verified (both `boot` files and the scripts, 2026-12-19; the fix's assumptions, 2026-12-20); whether the race happens on hardware is not tested | **Approved 2026-12-20 (D-M7):** a bsp-common uci-defaults script, `90_openmanet_wifi_config`, that runs `/sbin/wifi config` when `/etc/board.json` exists and exits 0. This restores 1.9's order without touching core. Why it works, checked in v25.12.7: uci-defaults run in `ls` order (`boot` lines 7–20), so `90_` runs before every script above; no core uci-defaults touch wireless; `wifi config` runs `mac80211.uc` and then each `detect_<driver>`, including netifd-morse's `detect_morse`, and both commit; every board gets bsp-common through its `bsp-*` package. Limit: like 1.9, it only sees radios whose driver has finished probing by then; the `10-wifi-detect` hotplug still adds later ones, after the defaults have run. Test it with a factory reset on every board (hardware test 13). **Replaced 2026-12-21 (step 27):** firmware `428cd0bf` restores 24.10's boot order in core (`kmodloader`, then `config_generate`, then `wifi config`, then the uci-defaults, with `/tmp/.config_pending` holding off the hotplug `wifi config` until then), and packages `c8b4f40` removes `90_openmanet_wifi_config`. Unlike D-M7, this also runs board.d after `kmodloader`, as on 1.9 (F2, PR-1, PR-2, PR-5 in 5.1) | core (step 27; packages before) |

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
3. **Keep `39b6e32`** (`+iwinfo` in netifd-morse). It is what makes `iwinfo=y` on every board.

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

**Userspace build check (U), 2026-12-19.** Every Morse userspace package was built in the v25.12.7 test tree for ekh-bcm2711 (aarch64) with the board's Morse options.
- **Unchanged from 24.10:**
  - the Morse packages each of the six boards selects are the same in 24.10 and 25.12;
  - all of them compile on GCC 14.3, musl and OpenSSL 3.5 (hostapd_s1g with 0 warnings).
- **What breaks.** The evidence is the build logs; the key items were re-checked by hand where marked.

  | # | Finding | Effect | Fix | Where |
  | --- | --- | --- | --- | --- |
  | U1 | APK rejects `mm8108-2.0.0`, `v0.1.0`, `v_0_7`, `v2.15.0`, `mm8108-2.2.3` and `main` as versions | **Build fails** (`morsecli`: `apk mkpkg` exit 99) | The 4.6 form; built with the original hashes | packages; morse-feed patch |
  | U2 | 25.12's `wrap_mirror` (`include/download.mk` 156–167) now spans several lines. `PKG_SOURCE_MIRROR:=0` empties `MIRROR`, so the else branch starts with a newline that splits the download command | **Clean-download builds fail** with bash's "unexpected EOF while looking for matching" quote error (seen in the logs). Affects `morsecli`, `hostapd_s1g`, `wpa_supplicant_s1g`, `smart-manager` and morse's `mm-board-config`. CI fails only when a tarball isn't already cached | Delete `PKG_SOURCE_MIRROR:=0`. Verified: a fresh download directory fetched the 2.2.3 tarballs and they matched their hashes. Corrected during the port (step 22): morse-feed's `morse-fw` needs the same fix and a numeric version, because `kmod-morse` depends on it (firmware `bd1f0e78`, patch 0020). No board builds `kmod-morse` | packages (4 recipes); morse-feed patch (mm-board-config, morse-fw) |
  | U3 | Same as M1 (duplicate BCFs) | Image fails | M1 | packages |
  | U4, U5 | Same as M2 and M4 (`iwinfo`) | — | M2, M4 (built and tested) | — |
  | U6 | morse-feed `main`'s recipes declare a plain `DEPENDS:= kmod-morse` | If taken as they are, `make defconfig` on ekh-bcm2711 (drivers `=m`) demotes the whole Morse stack, including `openmanet-morse-stack`, from `y` to `m`, so it leaves the image (reproduced) | Keep OpenMANET's own recipes (D-M3, below) | packages |
  | U7 | libcamera `v0.1.0` on host Python 3.13: pip builds PyYAML 6.0.1, whose `Cython<3.0` doesn't compile; the mojom generators `import imp`, which Python 3.13 removed | **Camera stack fails to build** (libcamera, mediamtx, camera-onvif-server, luci-app-camera). Not radio function | Use the packages feed's host `python-yaml` and `python-jinja2` instead of pip, and add patch `0007-mojom-drop-unused-imp-import.patch`. All four built | packages |
  | U8 | `camera-onvif-server`'s `PKG_MIRROR_HASH` (`4291671f…`) doesn't match the archive tag `v_0_7` gives today | Clean-download builds fail. Not new in 25.12: 25.12 and 24.10 pack git sources the same way | `PKG_MIRROR_HASH:=aa1f07f4…` (Verified: the archive in `dl/` hashes to `aa1f07f4…`). Morse `main` set the same hash in `90314fc` ("fix PKG_MIRROR_HASH"), and a fresh download into an empty folder gives it (step 22) | packages |

- **Also seen:**
  - **`morse.ko`:** both `kmod-mm6108` and `kmod-mm8108` install `lib/modules/6.12.122/morse.ko` (Verified: the file map of the built apks), so APK can't install both. ekh-bcm2711 already handles this by design:
    - `CONFIG_TARGET_PER_DEVICE_ROOTFS=y`;
    - both kmods are `=m`;
    - each device profile adds one driver and its firmware (`boards/ekh-bcm2711/target_diffconfig` lines 1–16: "They both provide morse.ko and must never be installed together").

    The port must keep this.
  - **regdb v2.15.0:**
    - Verified: v2.7.0 has 630 rows and v2.15.0 has 1,231;
    - the CSV header and column order are unchanged, so the parsers still work;
    - `FL` is replaced by `LI` (M11 now maps it);
    - every EU/CEPT country loses 2 MHz channels 2 and 6.
  - **`morse_mesh11sd`:** its `AUTORELEASE` version is invalid only outside git. CI uses src-git, so it is fine there.
  - **bsp-common:** it still writes opkg feed and key files (replaced in 4.12, A1 and A2).
  - **MIPS:** which packages need a MIPS (mipsel_24kc) build test for halowlink2 and ht-hd01-v2: hostapd_s1g, wpa_supplicant_s1g, libwpa_client_s1g, morsecli, smart_manager and openmanetd. The rest are noarch or scripts.
- **Not verified:** run-time behaviour on hardware, the MIPS, bcm2710 and imx builds, and builds of wireshark, openmanetd, bsp-* and ht-service.

Evidence: `/home/corey/openmanet-1.10-artifacts/userspace-audit/` (report, logs, scripts).

**Calibration files per device (D-M1 condition): checked 2026-12-19.** D-M1 was approved on condition that every device still gets its correct calibration (BCF) file. **It does, on all six boards:**
- every BCF name that 1.9 can select still exists in `/lib/firmware/morse/` on 25.12 after the M1 fix;
- the two files M1 removes from `mm8108-firmware` are installed by morse-board-config 2.2.3 with the same bytes.

- **How the BCF is chosen** (the same on 1.9 and 1.10):
  1. **The driver** (mm8108 2.2.3 `firmware.c` 1420–1435; mm6108 2.2.2 is identical) loads:
     - `morse/<bcf>` if the `bcf=` module parameter is set;
     - otherwise `morse/bcf_boardtype_<OTP>.bin`, if the chip's OTP board type is valid;
     - otherwise `morse/bcf_default.bin`.

     A missing file is logged as "BCF … not found". The name never comes from the device tree. No OpenMANET driver patch touches this.
  2. **netifd-morse** (OpenMANET's copy, which wins over morse-feed's) writes UCI `bcf` into `/etc/modules.d/mm6108` or `mm8108` and reloads the driver (`morse.sh` 141–181, 425–435).
  3. **UCI `bcf` is set by:**
     - `99_morse_radio_defaults`, by board name;
     - `99_halowlink2_defaults` and `99_ht-hd01-v2_defaults`;
     - netifd-morse's `detect_morse` (`lib/wifi/morse.sh` 100–127). It sets halowlink2's BCF, and `bcf_mf15457.bin` for a USB module whose OTP board type is 0. That USB fallback finds the bus with `iwinfo nl80211 path`, so it needs the C `iwinfo` (M2).
  4. **The board name** comes from the fork's bcm27xx image recipes (`SYSINFO_BOARD_NAME`, patch 992-0001, `01_sysinfo`) and the two ramips DTS `compatible` strings. None of these are upstream, so they must be ported unchanged (already in 2.3 and 4.4).

  | Board / image | Chip, bus | BCF | Chosen by | On 25.12 after M1 | Bytes vs 1.9 |
  | --- | --- | --- | --- | --- | --- |
  | ekh-bcm2711 and ekh-bcm2710, SPI | MM6108 SPI | `bcf_fgh100mhaamd.bin` | board name `bcm2711,mm6108-spi` or `bcm2710,mm6108-spi` → `99_morse_radio_defaults` | morse-board-config | Same (`55089af7…`) |
  | ekh-bcm2711 and ekh-bcm2710, SDIO | MM6108 SDIO | `bcf_mf04151.bin` | board name → `99_morse_radio_defaults` | bsp-bcm271x (not in either Morse set, so no clash) | Same (`e317084e…`) |
  | ekh-bcm2711 `mm8108-usb`, raven, venice | MM8108 USB | `bcf_boardtype_<OTP>.bin`, or `bcf_mf15457.bin` if OTP is 0 | driver OTP, or `detect_morse` | morse-board-config (0801, 0802, 0804, 0807, 0808, 0a01, 0a02, mf15457) | 0808 the same (`84834f88…`, was in `mm8108-firmware`); the rest change |
  | halowlink2 | MM8108 SDIO | `bcf_mm_hl2_ext.bin` | `detect_morse`, `99_halowlink2_defaults` | morse-board-config | **Changes** (`f9d51842…` → `3ed3beec…`) |
  | ht-hd01-v2 | MM6108 SDIO | `bcf_HD01_v2.bin` | `99_ht-hd01-v2_defaults` | bsp-ht-hd01-v2 | Same |
  | any board with no `bcf` and OTP 0 | – | `bcf_default.bin` → `bcf_failsafe.bin` | driver | morse-board-config | Same |

- **Why some bytes change.** This comes from the morse-feed move to `main` (section 1), not from D-M1:
  - morse-board-config goes from `mm8108-2.0.0` (22 BCFs) to `mm8108-2.2.3` (24 BCFs: the same 22 plus 0808 and `mm8108_m20_us`);
  - 6 keep their bytes (the four Quectel `fgh100m*`, `mf08651_4v3_us`, `wcx040_fc`) and 16 change;
  - the 2.2.3 BCF set is byte-identical to the `morse-firmware` commit `db4b69fd` that 1.9's `mm8108-firmware` and `mm6108-firmware` already pin (`diff -r` of the two tarballs; both tags point to `db4b69fd`).

  So 1.9 runs the 2.2.3 chip firmware with mostly 2.0.0 calibration files, and 1.10 runs it with Morse's matching 2.2.3 set. Devices that use a changed file: halowlink2, and MM8108 USB units whose OTP board type is 0, 0801, 0802, 0804, 0807, 0a01 or 0a02 (0801 and 0802 added in step 31, IMG-2). The RF effect is not measured (hardware test 14).
- **Symlinks don't matter:** the kernel firmware loader follows them, and morse-board-config installs regular files.
- **Feed order must stay:** the gateworks feed also has `mm8108-firmware` and `mm6108-firmware`. They would install a different `bcf_mm8108_m20_us.bin` (`7fdc1f9e…`) and a Silex `bcf_default.bin`. They lose today only because `openmanet_setup.sh` installs the openmanet feed first.
- **New risk (M18):** 25.12's boot order can make the board BCF defaults miss on a fresh install. Its fix was approved on 2026-12-20 (D-M7) and replaced on 2026-12-21 by 24.10's boot order in core (step 27).
- **Not verified:**
  - which OTP board type the deployed MM8108 USB modules (GW16167, GW16170, raven) report, and so which file they load;
  - the RF effect of the changed bytes;
  - full image builds.

Evidence: `/home/corey/openmanet-1.10-artifacts/bcf/` (hash lists `n200`, `n223`, `apk223`).

**Morse userspace patches on 2.2.3 (D-M3, M10): checked 2026-12-19 under the patch policy.** The policy keeps every patch that is custom or needed for Morse, unless it is already upstream or doesn't work. OpenMANET's `hostapd_s1g` and `wpa_supplicant_s1g` have the same 15 patches and the same `src/` folder. Each was checked against hostap `mm8108-2.2.3` plus morse-feed `main`'s 15 `mm81x` patches and `mm81x/src`.
- **Sources:**
  - the tarball is `hostapd_s1g-mm8108-2.2.3.tar.zst`, sha256 `6f9685a6…`, which matches morse-feed's `MORSE_HOSTAPD_S1G_HASH`;
  - all 15 Morse patches apply to the clean tarball;
  - the Morse feed copy is a clean checkout of `main` (`c6d0267`); its patches and `src/` are untouched.

  | OpenMANET patch | On 2.2.3 with the Morse set | Evidence |
  | --- | --- | --- |
  | 0004, 420, 421, 590, 621, 900, 901, 905 | Already there: the same files are in Morse's set | `cmp` |
  | 001 (frequency offsets) and 002 (forward patch for `6c3bf0c`), both by Morse | Already there | OpenMANET's `src/` with 001 and 002 applied gives `src/ap/ubus.c` and `wpa_supplicant/ubus.c` byte-identical to Morse's `mm81x/src`. Morse's two `ubus.h` files differ only by empty stubs for builds without ubus |
  | 600 (ubus support) | Already there | 174 of 174 added lines are in the tree; Morse's version only adds an `#ifdef UBUS_SUPPORT` guard |
  | 620 (DPP ubus notifications) | Already there | 61 of 61 added lines are in the tree; Morse adds its own DPP event calls |
  | 904 (log RSSI on DPP frames), by Morse | Already there, extended | RSSI is logged in `dpp_hostapd.c` (3161–3185) and `dpp_supplicant.c` (4430–4466); `handle_action()` passes `ssi_signal` (`ieee802_11.c` 6824, 6950). Morse's 907-SW-22943 and 910 add channel and frame-type fields to the same lines |
  | 907 (longer dwell on the DPP push-button retry scan), by Morse | Upstream in the 2.2.3 tarball | Clean `dpp_supplicant.c`: line 44 defines `PUSH_BUTTON_RETRY_SCAN_DWELL_TU (200)` and line 6350 sets `next_scan_dwell_duration`. Morse's 909 renames it `DPP_RETRY_SCAN_DWELL_TU` |
  | 950 (reject unauthenticated mesh SAE frames that crash the supplicant), OpenMANET `6eedf86` | **Not there: port it** | Applies by dry run. Its first hunk lands at line 1727, in `handle_auth_sae()`'s mesh anti-clogging branch (checked on an applied copy); `sae.c` applies with small offsets |

- **The recipes.** Keep OpenMANET's own recipes and move them to 2.2.3, with the numeric `PKG_VERSION` from 4.6 (`2.2.3`; the tag stays in `PKG_SOURCE_VERSION`):
  - **Why OpenMANET's own:** their custom parts are the split into separate hostapd and wpa_supplicant recipes, `DEPENDS:=+kmod-mac80211`, and the OpenMANET maintainer.
  - **What Morse's recipe has instead:** a plain `DEPENDS:= kmod-morse` (Makefile lines 35 and 109).
  - **The apsta files:** the `apsta-handler` files are identical in both.
  - **What changes:** `src/` becomes Morse's `mm81x/src`, and `patches/` becomes Morse's 15 `mm81x` patches plus 950. 001, 002, 600, 620, 904 and 907 leave, because each is already in that set. Corrected during the port (step 22): the patches are refreshed, not copied as they are. They applied with fuzz, each fuzzy hunk was checked, and the refreshed set gives byte-identical source (packages `b183da5`).
- **smart-manager:**
  - OpenMANET's one patch, `001-remove-debug`, is identical to Morse's `mm81x` copy;
  - it applies to `smart_manager-mm8108-2.2.3` (sha256 matches `MORSE_SMART_MANAGER_HASH`) with fuzz 2, so refresh it at port time;
  - OpenMANET's only other changes are `+kmod-mac80211` and a local `scons.mk` that is identical to Morse's.
- **morsecli:** neither side has patches. OpenMANET's only changes are `+kmod-mac80211` and the pinned version and hash. The `morsecli-mm8108-2.2.3` sha256 matches `MORSE_CLI_HASH`.
- **morse_cli** (OpenMANET's second recipe, M15) stays as it is. `boards/common/openmanet_diffconfig` line 9 turns it off.

Evidence: `/home/corey/openmanet-1.10-artifacts/hostap/RESULT.md` and `addcheck.py`.

**Decisions.** D-M1 to D-M6 were approved on 2026-12-19, D-M1 on condition that every device still gets its correct calibration files. D-M7 was approved on 2026-12-20.
- **D-M1:** fix M1 by removing the duplicate BCF install from `mm8108-firmware`. The condition was checked on 2026-12-19 and holds on all six boards ("Calibration files per device" above).
- **D-M2:** keep the approved `39b6e32`. With M2 it puts the C `iwinfo` in every image. (Withdrawn: the earlier proposal to replace it with a sysfs helper. The requirement of 2026-12-19 needs the command itself.)
- **D-M3:** move Morse userspace to mm8108-2.2.3 (M10).
- **D-M4:** add the EU/GB 2 MHz migration (M11).
- **D-M5:** the merged iwinfo source lives as `010-morse-s1g.patch` in the openmanet feed's iwinfo override. This is what was tested, and it needs no new repository. (Not chosen: an OpenMANET fork of iwinfo.)
- **D-M6:** the wifi-scripts change is a 2-line core edit in the firmware tree. (Not chosen: a feed copy of the whole package, 34 files and 12,059 lines.)
- **D-M7:** fix M18 with bsp-common's `90_openmanet_wifi_config`, which runs `/sbin/wifi config` before the scripts that edit radios. Replaced on 2026-12-21 (step 27, under the user's approval of every change that makes 1.10 behave like 1.9): firmware `428cd0bf` restores 24.10's boot order, and packages `c8b4f40` removes `90_openmanet_wifi_config`.
- 900-0022 and 900-0023: port them (patch policy, 2026-12-19; 4.9).

**Hardware test plan (per chip and bus).**
- **Boards:**
  - MM8108 USB: venice, raven, ekh-bcm2711.
  - MM8108 SDIO: halowlink2.
  - MM6108: ekh-bcm2710, ekh-bcm2711, ht-hd01-v2.
1. Boot: `dmesg` has no firmware version error; the BCF loaded matches the board ("Calibration files per device" table).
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
13. Factory reset on every board (M18): `uci show wireless | grep -e bcf -e ext_xtal`, `cat /etc/modules.d/mm*`, `dmesg | grep -i bcf` and `cat /sys/class/ieee80211/phy*/device/board_type`. The board BCF is set (table above), MM6108 has `enable_ext_xtal_init=1`, and `ls /etc/uci-defaults` is empty. **Corrected in step 31 (MOR-5):** except `50-ttyd` on halowlink2 and ht-hd01-v2, which patch 0022 keeps on purpose; 1.9 kept it too.
14. Range and link quality on halowlink2 and one MM8108 USB unit against 1.9, because their calibration bytes change (calibration table above).

**Not verified yet.**
- Anything on hardware.
- Driver builds for bcm2710, mt7621, mt76x8 and imx, and any build with the M12 patches.
- Whether the mm6108 driver also registers a 5 GHz band (only mm8108 was read; the 24.10 OpenMANET edits suggest it does).
- The C `iwinfo` ran only under qemu-user, which tested argument parsing and `nl80211 path` against a fake sysfs. Phy-name lookups, `info` and `assoclist` need a live radio (hardware test 8). Only aarch64 was built.
- The OpenMANET/luci fork (R9, 4.15).

### 4.11 R7: sysupgrade from 1.9.x to 1.10 keeping config

The requirement: a 1.9.x device can sysupgrade to 1.10 and keep its config, on every board. Three checks: whether 1.9 accepts the 1.10 image and hands over the backup; what the upstream release notes say; and what 1.10 does with the restored config on its first boot. Everything below was checked in source (the fork, v25.12.7, the feeds) or with a test, except where it says otherwise.

**Summary.** The requirement can be met, but not with a straight port.
- **Blocks or damages the upgrade:** halowlink2 refuses to keep config (S1). Wi-Fi settings are reset on raven (S4), and on halowlink2, ht-hd01-v2 and venice (S5). HaLow can stay down for AR, CO, KR, SG and every CEPT country using 2 MHz (S7).
- **Breaks after the upgrade:** Morse's first-boot defaults never apply and the script re-runs at every boot (S6). The LuCI terminal and camera pages stop loading (S8). The DHCP client identity changes (S9, decided).
- **New in 1.10 versus already broken on 1.9:** S4, S6, S7, S8 and S9 are new: they come from 25.12 or from moving the Morse feed to `main`. S1, S2 and S5 already happen when a 1.9 device upgrades to another 1.9 image.

**How the upgrade runs.**
- **The old system does the upgrade.** The image check, the backup and the flash write all run 1.9's own code. These files are byte-identical to stock 24.10: `sbin/sysupgrade`, `fwtool.sh`, `common.sh`, `do_stage2`, the platform `platform.sh` files and mtd's `jffs2.c`.
- **What the backup holds.** It holds the changed conffiles plus the files listed in `/etc/sysupgrade.conf` and `/lib/upgrade/keep.d/`. `/etc/board.json` is never in it: the default mode lists only those files, and the overlay mode drops it explicitly (1.9 `sbin/sysupgrade` line 215).
- **The first 1.10 boot.** Preinit restores the backup (`80_mount_root`, identical in the fork and v25.12.7). Because `/etc/board.json` is missing, `board_detect` runs and sources every `/etc/board.d/*` script: in v25.12.7 from the new preinit hook `82_config_generate`, and since step 27 (`428cd0bf`) from `config_generate` in `/etc/init.d/boot`, after `kmodloader`, as in 1.9. Then `/etc/init.d/boot` runs every uci-defaults script in the 1.10 image, as on any first boot.

**Images and flash (per board).** Evidence: `/home/corey/openmanet-1.10-artifacts/r7/images/R7-images.md`, with the image metadata, blob hashes and test harness next to it.

| Board | Verdict |
| --- | --- |
| ekh-bcm2711, ekh-bcm2710, raven | OK. Same MBR layout (64 MiB FAT + 4092 MiB, or 1024 MiB on bcm2710), the same `SUPPORTED_DEVICES` and compat 1.0. The backup goes through `/boot/sysupgrade.tgz` and `79_move_config` |
| halowlink2 | **Blocked (S1).** Must also measure backup space (S3) |
| ht-hd01-v2 | OK on metadata, format and backup handoff. Size not measured: no ht-hd01-v2 image exists on this host (S3) |
| venice | OK for every Venice board except GW82xx-2x (S2) |

**Release notes.**
- **The general claim.** Every 25.12 release from 25.12.0 to 25.12.6 says an upgrade from 24.10 "should be transparent on most devices".
- **The listed exceptions.** None of them is an OpenMANET board.
- **What they don't cover.** Nothing describes moving from opkg to APK on an upgraded device (4.12 covers it).
- **What applies to us.** 25.12.0 changed the DHCP client identity (S9), and 25.12.6 added the `sendclientid` option. The sysupgrade fixes in 25.12.3 apply only to upgrades from 25.12.
- **Gaps in the record.** v25.12.7 has a tag but no GitHub release. openwrt.org refused automated fetches.

Evidence: `/home/corey/openmanet-1.10-artifacts/r7/relnotes/` (release bodies, with `SOURCE.txt`).

**Findings and fixes.** "New" means new in 1.10. "1.9" means a 1.9-to-1.9 upgrade already does this.

| # | Finding | Effect | New? | Status | Fix | Where |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | halowlink2 devices report compat 1.1: the fork's mt7621 `board.d/05_compat-version` lines 19–20 default every mt7621 board to `1.1`, and v25.12.7 does the same. `Device/morse_halowlink2` (mt7621.mk 2126–2137) sets no `DEVICE_COMPAT_VERSION`, so its image says 1.0 | 1.9's `fwtool.sh` refuses to keep config: its minor-version check (line 73) refuses any difference, because `${x#.*}` strips nothing. The only ways through are `--ignore-minor-compat-version`, `-F`, or LuCI's "Force upgrade" | 1.9 | Verified (source; image metadata from 1.8.0) | Set `DEVICE_COMPAT_VERSION := 1.1` in the ported recipe. Checked: with compat ≠ 1.0, `metadata_json` (identical in the fork and v25.12.7) writes `new_supported_devices`, which still lists `morse,halowlink2`. Check `uci get system.@system[0].compat_version` on real units (test 16) | firmware |
| S2 | Venice GW82xx-2x: the board name `gateworks,imx8mp-gw82xx-2x` isn't in `gateworks_venice`'s `SUPPORTED_DEVICES`, in the fork or in v25.12.7. Patch 504 adds the board, and `02_network` has a case for it | The upgrade needs `-F` | 1.9 | Verified | Add the name to `gw_venice`'s `SUPPORTED_DEVICES` | firmware |
| S3 | halowlink2 and ht-hd01-v2 keep the backup in the JFFS2 space left after the image | If the 1.10 image leaves too little room, the backup is lost without an error: 1.9's mtd `jffs2.c` `pad()` ignores the return values of `mtd_erase_block` and `write`. The 1.8.0 halowlink2 image left 524,288 B | 1.9 | Verified (code); 1.10 sizes not measured | Measure the free space when each image is built; release-note a minimum | build check |
| S4 | raven: 25.12's preinit `82_config_generate` sorts before bsp-common's `82_openmanet_restored_wireless`, so `board_detect` runs raven's `board.d/03_openmanet_wifi` before the "restored wireless" marker exists. In 1.9, `board_detect` ran later, from `/etc/init.d/boot` (line 53) | Raven's Wi-Fi on `radio0`/`radio1` resets to channel 6/36, country US, SSID `openmanet`/`openmanet_5g`, key `openmanet`. The uci-defaults still see the marker | New | Verified (both preinit sets and both scripts) | Rename the hook `81_openmanet_restored_wireless`: it then runs after `80_mount_root` restores the backup and before `82_config_generate`. Since step 27 (`428cd0bf`), `board_detect` runs from `/etc/init.d/boot` again, as in 1.9, and the hook still runs before it | packages |
| S5 | The marker covers only bcm2710 and bcm2711 boards (the hook's board case, added by packages PR #49, `15fc17c`). Unguarded: venice `board.d/03_openmanet_wifi` (GW75xx only), `99_halowlink2_defaults` and `99_ht-hd01-v2_defaults`. Guarded, but no marker exists off bcm27xx: `99_morse_radio_defaults` and `97_2g_radio_defaults` | On halowlink2, ht-hd01-v2 and venice: every Morse radio goes back to channel 42 and country US, with the power-save, TWT and multicast options reset. A node outside the US then transmits on US channel 42. 2.4 GHz radios go to channel 6. The SSIDs and keys go back to `openmanet`, and halowlink2's LED sections are rewritten. In the venice script `channel` isn't cleared between radios, so a radio that is neither 2g nor 5g gets the previous radio's channel | 1.9 | Verified (scripts; the 1.9 boot order) | Drop the hook's board case. Guard venice's board.d Wi-Fi function and the Wi-Fi parts of the two `99_*_defaults` with the marker, keeping the BCF (only set it when missing, as `99_morse_radio_defaults` does). The marker checks `/sysupgrade.tgz` and `/tmp/sysupgrade.tar`, and the backup reaches `/sysupgrade.tgz` on every board (images report). Done in the port (step 22: `039d9bb`, `5ee7b66`, `98f0069`). raven's copy had the same `channel` carry-over as venice's; both now clear it for each radio. The LED sections of halowlink2 and ht-hd01-v2 are still rewritten, as this fix covers only Wi-Fi | packages |
| S6 | Morse `main` moved `/lib/functions/morse.sh` from morse-bundle into its own netifd-morse. OpenMANET's netifd-morse override replaces Morse's, and it has no `lib/functions/` | morse-bundle's `95-morse-wireless-defaults` runs `morse-wireless-defaults`, which exits 2 at line 13 (`. /lib/functions/morse.sh`) before doing anything. The script is kept and re-runs at every boot, logging to the kernel log. Morse's first-boot wireless defaults never apply on a fresh install; 1.9's copy sourced `morse_utils.sh`, which OpenMANET ships. Morse's own `99-migrate-eu-channels` is missing for the same reason | New | Verified: the busybox ash test exits 2; `uci_apply_defaults` keeps failing scripts (v25.12.7 `boot` lines 7–20) | Ship Morse `main`'s `lib/functions/morse.sh` and `99-migrate-eu-channels` in OpenMANET's netifd-morse, and bump `PKG_RELEASE`. No OpenMANET script sources both `morse.sh` and `morse_utils.sh` (both define `_get_regulatory`) | packages |
| S7 | morse-regdb goes from v2.7.0 to v2.15.0 (M10, M11). Same CSV header in both, so OpenMANET's parser still reads it | `_get_regulatory` fails for a lost combination, and netifd-morse's setup returns without starting HaLow (`morse.sh` 1100–1103, 1159–1162). With no `s1g_chanbw` set, a renumbered channel lands on another width and frequency. Lost: 2 MHz ch2 and ch6 in all 37 CEPT codes (EU, GB, DE, FR …); country `FL`; 10 KR and 7 SG combinations. No AR, CO or KR row keeps its width and centre frequency: AR and CO moved to a new channel plan (`80211_revmf`, on a grid 0.5 MHz away). SG keeps 5 of 12; US keeps all 48 | New | Verified: CSVs rebuilt from both tags; `regcmp.py` and `freqmatch.py` | Widen M11 to every lost combination: start from Morse's `99-migrate-eu-channels` (it handles only `EU`); map `FL` to `LI`; move every other lost or renumbered entry to the default channel of its country (`auto`). Release-note it | packages (M11) |
| S8 | Morse `main`'s `50-ttyd` (morse-bundle) and `95-luci-app-camera` write `uhttpd.main.reverse_proxy` entries. The terminal page is pointed at `/ttyd` (`url_override`), and the camera page loads `/mediamtx/webrtc/…` and `/mediamtx/hls/…`. Neither 1.9's uhttpd nor v25.12.7's has a reverse proxy: neither `uhttpd.init` has any proxy handling. 1.9's Morse feed used direct ports | The LuCI terminal page (luci-app-ttyd: ekh-bcm2710, ekh-bcm2711, raven, venice) and the camera streams (luci-app-camera: ekh-bcm2711, raven) don't load, on new installs and on upgrades. `50-ttyd` runs on an upgrade because a 1.9 config has no `defaults_version` | New | Verified (scripts, `term.js:12`, `cameras.js` 1084–1086, both `uhttpd.init`) | Port Morse's uhttpd `0018-reverse-proxy.patch` and its `reverse_proxy` → `-Y` init lines, with the `0001` port already planned (4.2). They come from MorseMicro/openwrt `3.3-dev` (`a750067b`), where uhttpd is at the same source as 1.9 (`7e64e8ba`). On `93b05e0b`, after 0001, 3 hunks fail with patch's default fuzz (`main.c` 2 and 3, `uhttpd.h` 2); with `-F3`, only `main.c` hunk 3 fails. It adds 695 lines, including a new `proxy.c`. Its commit subject is "Vibe-coded reverse proxy", and upstream uhttpd doesn't have it (`93b05e0b`). **Approved 2026-12-20 (D-S6).** Review it closely at port time: it is new network-facing code. (Not chosen: patching the two Morse scripts back to direct ports.) | core patch |
| S9 | 25.12 sends a random client identity by default. Since 25.12.0, `14_network-generate-duid` sets a random DUID-UUID, and `dhcp.sh` and `dhcpv6.sh` send it. 24.10 sent no DHCPv4 client identifier unless `clientid` was set, and its DHCPv6 client used its MAC-based DUID (DUID-LL) | Upstream DHCP servers see a new client, so leases and reservations change | New | Verified (both versions of the scripts) | **Decided 2026-12-20:** restore the 24.10 behaviour with 25.12's `sendclientid` option. **Approved 2026-12-20 (D-S7):** a 2-line core edit to netifd's `dhcp.sh` and odhcp6c's `dhcpv6.sh`, so it also covers interfaces that openmanetd's setup later switches to DHCP (`lan`, `ahwlan`) or creates (`wan`) | core edit |
| S10 | `99-migrate-beacon-int-config` (OpenMANET netifd-morse) moves `beacon_int` from every wifi-device to its interfaces, mac80211 radios included. 1.9's patched shell scripts read it per interface; 25.12's ucode handler reads it only on the wifi-device (`wireless.wifi-device.json`; `hostapd.uc` 522) | A mac80211 radio's custom beacon interval is ignored after the upgrade and falls back to 100 TU | New on 25.12 | Verified (source) | Limit the script to `type=morse`. For mac80211 radios, move a value the 1.9 run already put on an interface back to the device | packages |
| S11 | `98-disable-duplicate-morse-wifi` removes every non-Morse wifi-device that shares a `path` with another device. 25.12's `mac80211.uc` writes one wifi-device per radio, all with the same `path`, for a phy that reports several radios | All radios of such a phy are deleted | New trigger | Verified (source). No such driver is built into any image: `kmod-mt7996e` and `kmod-ath12k` are `=m` | Delete a non-Morse device only when a `type=morse` device has the same path | packages |
| S12 | `99-23.05-reconf` and `99-migrate-thin_lmac` (the latter with `uci delete` and no `-q`) | Exit 1 only when the last section in `/etc/config/wireless` is a non-Morse wifi-device. The script is then kept and re-runs at every boot. Rare: `mac80211.uc` writes each device followed by its interface | 1.9 | Verified (busybox test with v25.12.7 `functions.sh`; it corrects the R7 config report's broader claim) | `uci -q` and `exit 0` | packages |
| S13 | `system.timezone` set with no `zonename` | 25.12 defaults `zonename` to `UTC` (`init.d/system` 12–13), and `zoneinfo-core` (in every image) has `UTC`, so local time becomes UTC | New | Verified. openmanetd, the LuCI system page and the Morse wizard all write both options, so only a hand-edited config is hit. **Superseded by AU-1 (step 28; noted in step 31, SC-4):** `init.d/system` is 1.9's again, so a `timezone` with no `zonename` behaves as on 1.9, and no release note is needed | Release note | — |
| S14 | Restoring a 1.9 backup on a running 1.10 install (`sysupgrade -r` or LuCI "Restore backup") | Only untars the backup (v25.12.7 `sbin/sysupgrade` 350–364). The uci-defaults migrations (M11, S10, Morse's) ran on first boot and are gone | New relevance | Verified | Release note: upgrade 1.9 devices with sysupgrade, not with a restore on a fresh 1.10 | — |
| S15 | The policy scripts `14_openmanet_set_ula`, `16_openmanet_roip`, `30_rpi-camera-services` and `50_openmanet_bluetooth` run again | They set the ULA prefix, switch tailscale on or off by mesh-gate role, enable the camera service, and rewrite the bluetoothd policy. `50_openmanet_bluetooth` exits 1, and re-runs at every boot, when `/etc/bluetooth/main.conf` is missing | 1.9 | Verified (scripts) | None proposed: they look intended | — |
| S16 | The restored opkg files (`/etc/opkg/customfeeds.conf`, keys) | Do nothing under APK | New | Verified | None: leave them (4.12 A4) | — |
| S17 | raven and venice: 25.12 runs board.d in preinit (`82_config_generate`), before any `wifi config`. A fresh install or factory reset has no `/etc/config/wireless` yet, so `board.d/03_openmanet_wifi` finds no radios. On 1.9, `board_detect` ran from `/etc/init.d/boot` after `kmodloader`, whose phy events had already run `wifi config` | raven's and venice's OpenMANET Wi-Fi defaults (SSID `openmanet`/`openmanet_5g`, psk2, key `openmanet`, channel 6/36, country US) never apply on a fresh install | New | Verified (found during the port, step 22). **Corrected 2026-12-20 (step 25 review, PR-1): the premise is false.** 1.9's `/etc/init.d/boot` touches `/tmp/.config_pending` before `kmodloader` and removes it after `config_generate` (lines 43–56), and 1.9's `wifi_config` returns while that file exists (`/sbin/wifi` line 65). So on 1.9 too, `03_openmanet_wifi` found no radios on a fresh install, and these defaults never applied: Morse's `95-morse-wireless-defaults` set the radios up. 25.12's `/sbin/wifi` has no such guard, so `91_openmanet_board_wifi` now really runs, and its radio0/radio1 loop doesn't check the radio type: it rewrites the Morse radio (SSID `openmanet`, psk2, key `openmanet`, country US, `disabled=0`), and `95-morse-wireless-defaults` then skips it. See 5.1 | Move the function to a UCI default, `91_openmanet_board_wifi`. It runs after bsp-common's `90_openmanet_wifi_config` has added the radios and before Morse's `95-morse-wireless-defaults`, tests the marker, and clears `channel` for each radio (packages `5ee7b66`). **Undone 2026-12-21 (step 27):** with 24.10's boot order back (`428cd0bf`), the function is again `board.d/03_openmanet_wifi` with 1.9's content, so it runs where it ran on 1.9. It now changes only mac80211 radios, clears `channel` for each radio, also enables the default AP (25.12's `mac80211.uc` puts `disabled=1` on the wifi-iface), and venice's copy tests the marker (packages `deef3f1`) | packages |
| S18 | 25.12's `mac80211.uc` puts `disabled=1` on the default wifi-iface and nothing on the wifi-device (M7). Other scripts also enable a radio only with the device's `disabled=0`, or look for the device's `disabled=1`: raven's and venice's Wi-Fi function, `99_halowlink2_defaults`, `99_ht-hd01-v2_defaults`, and Morse's `morse-wireless-defaults` (`_change_device_defaults` acts only on a device with `disabled=1`) | Their 2.4 and 5 GHz APs stay off on a fresh install. halowlink2's AP would come up open once enabled, because it relied on Morse's script for psk2 | New | Verified (found during the port, step 22) | The board scripts also set `default_<radio>.disabled=0` (`5ee7b66`, `98f0069`). halowlink2 sets psk2 itself, on mac80211 radios only, so the HaLow AP keeps SAE. Firmware patch 0021 on all six boards makes Morse's script use the default wifi-iface's `disabled` when a mac80211 device has none, and clear it when it enables the radio (`6c702f5f`) | packages; firmware patch |

The fork's netifd options (`neighgcthresh`, `arp_announce`) and uhttpd's `extra_header` keep working only because 4.2 carries their patches. netifd, fw4, dnsmasq, batman-adv and the other restored configs read the same on 25.12 (config report, sections 3.1–3.10). The config report says `DEVICE_COMPAT_VERSION` must stay 1.0 on all six boards. That is wrong for halowlink2 (S1).

Evidence: `/home/corey/openmanet-1.10-artifacts/r7/config/`. It holds:
- the config report (`R7-config-agentB.md`; its `S/` paths are now in this folder);
- `regdb/`: both CSVs, `regcmp.py`, `freqmatch.py` and their output;
- `mm-uhttpd/`: Morse's uhttpd files and `SOURCE.txt`;
- `tests/`: the busybox tests.

**Decisions.** All eight were approved on 2026-12-20, as recommended.
- **D-S1:** set `DEVICE_COMPAT_VERSION := 1.1` for halowlink2 (S1).
- **D-S2:** add `gateworks,imx8mp-gw82xx-2x` to venice's `SUPPORTED_DEVICES` (S2).
- **D-S3:** extend the restored-wireless marker to every board, with the hook renamed `81_` (S4, S5). It changes 1.9's behaviour on halowlink2, ht-hd01-v2 and venice: their Wi-Fi settings would then survive an upgrade.
- **D-S4:** ship `morse.sh` and Morse's EU migration in OpenMANET's netifd-morse (S6).
- **D-S5:** widen M11 (D-M4 covered EU/GB 2 MHz and `FL`) to every lost combination, with renumbered AR, CO and KR channels going to `auto` (S7).
  - Corrected during the port (step 22, packages `25535a8`): a lost or renumbered numeric channel goes to its country's default channel, not to `auto`. netifd-morse refuses `channel=auto` for mesh and adhoc interfaces (`morse.sh` lines 829 and 840: "cannot have channel=auto in this mode"), so `auto` would leave a mesh node's HaLow down. The default channel is the middle channel of the configured width if the country still has that width, otherwise of its widest one (Morse's `_get_s1g_default_channel`); `auto` is used only if the country has no default. `channel=auto` stays `auto`, with a stale width or op class dropped. Morse's own script turns an EU `auto` with a 2 MHz width into a numeric channel, which netifd-morse refuses for EU and GB APs without `svt_restricted_mode`; this one keeps `auto`. EU and GB nodes on 1.9 already needed `svt_restricted_mode` for a numeric channel on an AP and for any mesh (`morse.sh` 733–735, 781, 828, 839, the same in 1.9), so the new default channel is accepted wherever the old channel was.
  - The script keeps Morse's file name, `99-migrate-eu-channels`, runs only after a sysupgrade (`/sysupgrade.tgz`), and runs once: `system.@system[0].morse_regdb_migrated=2.15.0` records it. 53 test cases pass.
  - JP needs no migration: regdb v2.15.0 keeps all of JP's v2.7.0 rows and only adds channels 94–96 (847–848 MHz). `channel=auto` gives the same width and op class with both regdb versions.
- **D-S6:** port Morse's uhttpd reverse-proxy patch and its init lines for the terminal and camera pages (S8); the patch policy covers it, because Morse's packages need it. (Not chosen: patching Morse's two scripts back to direct ports.)
- **D-S7:** restore the 24.10 DHCP behaviour (S9) with a 2-line core edit to netifd's `dhcp.sh` and odhcp6c's `dhcpv6.sh`: when `sendclientid` is unset, use `auto` if `clientid` is set, and otherwise `none` (DHCPv4) or `hardware` (DHCPv6). (Not chosen: a bsp-common uci-defaults script, which would set the option only on the DHCP interfaces present at upgrade time and miss those openmanetd's setup switches to DHCP or creates later.)
- **D-S8:** make the three small packages fixes S10, S11 and S12. The 4.8 approval covered only its three commits, so these need their own.

**Hardware tests (added to 4.10's list).**
15. On every board: sysupgrade a real 1.9.x unit with a changed config (HaLow country and channel, SSID and key on every radio, LAN address). `uci export` is the same before and after, apart from the documented migrations (S7, S10).
16. halowlink2: `uci get system.@system[0].compat_version` on real units first (expected 1.1); then a plain `sysupgrade` keeps config (S1).
17. halowlink2 and ht-hd01-v2: the free JFFS2 space after the 1.10 image is written, and the backup is restored (S3).
18. The LuCI terminal and camera pages load (S8).
19. The upstream DHCP server sees the same client identity as with 1.9 (S9).

**Not verified yet.**
- The 1.10 image sizes and backup space on halowlink2 and ht-hd01-v2 (S3).
- Anything on hardware, including the compat value on real halowlink2 units.
- How the Morse drivers handle AR and CO without a channelization option (the config report, section 3.3).

### 4.12 R5: APK repository setup on the device

The question: how a 1.10 device finds and trusts OpenMANET's package repository under APK, what replaces bsp-common's two opkg files, and what happens to the opkg files a 1.9 backup brings back (S16). Checked on 2026-12-20 in the v25.12.7 tree, in the apk-tools 3.0.5 source that 25.12 builds (`b5a31c0d`; the tarball matches `PKG_MIRROR_HASH`), in LuCI `openwrt-25.12` (`4574ce5`), against the published packages-repo and downloads.openwrt.org, and with tests using the host apk 3.0.5.

**Summary.**
- **Two bsp-common files change.** The feed script writes APK lines instead of opkg lines (A1). A packaged public key replaces the opkg key script (A2). As on 1.9, every image, local builds included, then trusts the OpenMANET repository and lists its `openmanet` feed and target feed.
- **The LuCI Software page needs a new package name.** 25.12's LuCI has no `luci-app-opkg`; `luci-app-package-manager` replaces it (A3).
- **The opkg files restored from a 1.9 backup are harmless** (A4, which closes S16).
- **A risk 1.9 already has:** upstream's feeds follow the live release branch, so an upgrade can swap a package OpenMANET patches for upstream's build (A5). On 1.9 this applies to uhttpd today.
- **It needs the production key from R6 (4.13).** Its public half goes into bsp-common.

**How 25.12 sets up APK on a device.**
- **Repository lists.** apk reads `/etc/apk/repositories` and every `*.list` file in `/etc/apk/repositories.d/` and `/lib/apk/repositories.d/`. It skips files with other endings (apk `database.c` 1428–1433, 2153–2161). Each line is the URL of a `packages.adb` index, and may start with a `@tag`.
- **`distfeeds.list`.** base-files writes it at build time (Makefile 252–255; `FeedSourcesAppendAPK`, `include/feeds.mk` 49–60). It holds the target line `%U/targets/%S/packages/packages.adb`, then `base`, then one line per enabled feed. `%U` is `CONFIG_VERSION_REPO`, by default `https://downloads.openwrt.org/releases/25.12.7` (`include/version.mk` 35–36). As on 1.9, the `openmanet`, `morse` and `gateworks` lines point at directories that upstream doesn't have.
- **`customfeeds.list`.** The apk package ships it as its only conffile (apk Makefile 74–76, 88). LuCI's Software page shows and edits only `customfeeds.list`, `distfeeds.list` and `/etc/apk/repositories` (`package-manager.js` 898–921; ACL lines 11–13 and 29–31).
- **Keys.** apk loads every file in `/etc/apk/keys/` and `/lib/apk/keys/` (`context.c` 151–167). It matches an index signature by the key's fingerprint (a SHA-512 of the public key), not by file name (`crypto_mbedtls.c` 191–208, `adb.c` 1373). base-files copies the build's `public-key.pem` there unless `CONFIG_BUILDBOT` is set (Makefile 123–129). OpenMANET doesn't set it.
- **Signing.** The build signs the package indexes with `private-key.pem` in the build root. It doesn't sign the packages themselves (4.13 K1). If there is none, it makes a throwaway ECDSA P-256 pair (`rules.mk` 296–297; `package/Makefile` 62–80 and 128–143). OpenWrt's own `openwrt-25.12.pem` has the same format: P-256, plain PEM. Signature checking stays on, because `CONFIG_SIGNED_PACKAGES` and `CONFIG_SIGNATURE_CHECK` default to y (`config/Config-build.in` 59–65).
- **Image signatures.** 25.12's sysupgrade still checks image signatures against `/etc/opkg/keys`, but only when `ucert` is installed (`fwtool.sh` 1–25). No OpenMANET image has `ucert`, so dropping the opkg key changes nothing there.

**What 1.9 does today.**
- **The feed script.** `15_openmanet_custom_feeds` runs on first boot and again after every sysupgrade, so a user's own lines never survive an upgrade. It empties `/etc/opkg/customfeeds.conf` and writes two lines:
  - `…/packages-repo/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}/openmanet`;
  - `…/targets/${DISTRIB_TARGET}/packages`.
- **The key script.** `init.d/openmanet-opkg-key` writes the usign key `a0e0dd4a324a953d` at every boot. It replaced a packaged copy in `253050b`. The removed `17_openmanet_opkg_key` gives the reason: a packaged file would clash with the one base-files installs in signed builds.
- **The published repository.** The device lists only the `openmanet` feed and the target feed. packages-repo publishes:
  - `24.10/packages/<arch>/<feed>/`, for every feed (8 on aarch64_cortex-a72);
  - `24.10/targets/<target>/<subtarget>/packages/`.
- **Its signatures.** The two directories the device uses, checked on aarch64_cortex-a72 and bcm2711, each hold a `Packages` index with a usign signature. The root holds `openmanet.pub`, the same key.

**Findings.**

| # | Finding | Effect | New? | Fix | Where |
| --- | --- | --- | --- | --- | --- |
| A1 | `15_openmanet_custom_feeds` writes opkg `src/gz` lines to `/etc/opkg/customfeeds.conf` | apk never reads them, so a 1.10 device has no OpenMANET feeds | New (APK) | Rewrite it for APK (D-A1). Write `https://openmanet.github.io/packages-repo/${DISTRIB_RELEASE}/packages/${DISTRIB_ARCH}/openmanet/packages.adb` and `…/targets/${DISTRIB_TARGET}/packages/packages.adb` into `customfeeds.list`, replacing only lines for packages-repo. `DISTRIB_RELEASE` is `25.12`, so the device uses `packages-repo/25.12/`. A prototype passes 4 busybox ash tests, run with busybox applets only: fresh install, second run, a user's line kept with the release moved, file missing | packages (bsp-common) |
| A2 | `openmanet-opkg-key` installs a usign key in `/etc/opkg/keys` | apk ignores it. With no OpenMANET key in `/etc/apk/keys`, apk warns "UNTRUSTED signature" and loads 0 packages from the repository (test 2) | New (APK) | Ship the production APK public key (R6, 4.13) as `/etc/apk/keys/openmanet-packages.pem` in bsp-common. Delete the init script and the two Makefile lines that install `files/init.d/*`, and bump `PKG_RELEASE` from 7 to 8. A packaged file is now safe, for three reasons: its name differs from base-files' `public-key.pem`, so nothing clashes; apk matches keys by fingerprint (test 1); and a sysupgrade backup never contains package-owned files that aren't conffiles (v25.12.7 `sbin/sysupgrade` 173–179 for the default backup, 202–233 for the overlay backup) | packages (bsp-common) |
| A3 | 25.12's LuCI has no `luci-app-opkg` (only a stray `po/` folder). `luci-app-package-manager` declares `PKG_PROVIDES:=luci-app-opkg`, but a `.config` request doesn't follow provides | No LuCI Software page on any board. 1.9 requests the page on all six boards (`openmanet_diffconfig` 153) | New | Replace the request with `CONFIG_PACKAGE_luci-app-package-manager=y` (D-A4). The page moves from `admin/system/opkg` to `admin/system/package-manager`. Add the new page name to the five `admin-system-opkg` rules in `luci-theme-openmanetargon`: `dark.css` 733 and 874, `cascade.css` 3508, 3512 and 3535 | firmware (board config); packages (theme) |
| A4 (S16) | A 1.9 backup brings back `/etc/opkg/customfeeds.conf` (an opkg conffile that the 1.9 feed script changes) and `/etc/opkg/keys/` (an opkg conffile directory) | None: nothing on 1.10 reads `/etc/opkg`. apk and LuCI read only `/etc/apk`, and `ucert` isn't installed | New | None: leave them. Release note: opkg feeds aren't migrated, and packages added with opkg after flashing must be reinstalled with apk | — |
| A5 | Upstream's feeds follow the live release branch. `releases/25.12.7/packages/<arch>/<feed>/packages.adb` is the same file as `releases/packages-25.12/…`: same ETag, changed 2026-12-19. The same holds for 24.10.5. `distfeeds.list` lists these feeds with no tag | `apk upgrade`, or the Upgrade button on LuCI's Updates tab, takes the higher version and replaces OpenMANET's build of a package it patches (test S1). At risk: `base-files` (its version counts only OpenMANET's commits: `10~be3d18fc70`, against upstream's `1722~be3d18fc70`; added in step 31, SC-7), `netifd`, `uhttpd`, `iwinfo`, `wifi-scripts`, `hostapd`/`wpad`, `odhcp6c` and `iw` (base feed); the LuCI packages built from OpenMANET/luci (R9); `batctl-full`. Kernel modules are safe: each depends on the exact kernel build, `kernel=6.12.122~<hash>-r1`, where the hash is taken from the kernel config (`include/kernel.mk` 216; `kernel-defaults.mk` 129) | 1.9, live today: upstream's 24.10 base feed has `uhttpd …-r6`, and 1.9.0-dev builds `-r4`. None on 1.10 yet: of the 179 package names the 25.12 test-tree build (aarch64_cortex-a72) shares with upstream, none has a lower version than upstream's | D-A2 | packages (bsp-common), or none |
| A6 | venice sets `CONFIG_VERSION_REPO="https://github.com/OpenMANET/firmware/tree/24.10"` (`target_diffconfig` 9). Its `distfeeds` lines then point at a GitHub web page, not a repository (seen in a local venice build root) | No upstream feed works on venice. The other five boards use the default | 1.9 | Delete the line (D-A3) | firmware (board config) |

**Tests.** All with the host apk 3.0.5 from the 25.12 test tree, and throwaway test keys that were never printed.
1. **Trusted repository.** The 30 OpenMANET packages from the test tree were indexed and signed with a test key. In a test root, the public key was installed as `openmanet-packages.pem` and the repository listed in `customfeeds.list`. `apk update` loads 30 packages, and `apk fetch bsp-common` downloads one.
2. **Key removed:** "UNTRUSTED signature", and 0 packages.
3. **Key only in `/lib/apk/keys`:** 30 packages.
4. **Repository listed only in a `.conf` file:** ignored, 0 packages.
5. **A missing repository next to the good one:** a warning, and the good one still loads.
6. **Upgrades (S1, S2).** Two repositories hold a package of the same name, and upstream's version is higher.
   - Untagged: `apk upgrade` replaces the OpenMANET build.
   - Tagged `@openwrt`: `apk upgrade` doesn't replace it. `apk add upstream-only` fails with "masked in: @openwrt". `apk add upstream-only@openwrt` works and brings its dependency from the tagged repository. OpenMANET packages install normally only if none of their dependencies is upstream-only; one that needs an upstream package fails the same way (corrected in step 31: 5.2, OF-A).
   - LuCI's package list (`apk query --available`) still shows the tagged repository's packages. Its Updates tab therefore still offers the higher version, and its Upgrade button (`apk upgrade <name>`) changes nothing.
   - LuCI's manual-install box refuses names that aren't in that list (`package-manager.js` 875–878), so `name@openwrt` can't be installed from LuCI.

**For R6 and R12.**
- Release builds must put the production key pair in the build root as `private-key.pem` and `public-key.pem`. Then the indexes and base-files' installed key both use it (4.13).
- `packages-repo/25.12/` must hold `packages/<arch>/openmanet/packages.adb` and `targets/<target>/<subtarget>/packages/packages.adb` for every board.
- Until CI publishes `25.12/`, those two lines only warn (test 5).
- On 2026-12-20, upstream's 25.12.7 directory had a target repository only for halowlink2's `ramips/mt7621`. Until upstream publishes the rest, the `distfeeds` target line also only warns on the other five boards:
  - `targets/bcm27xx/` had only `bcm2708` and `bcm2712`, so not `bcm2710` or `bcm2711`;
  - `ramips/mt76x8` and `imx/cortexa53` had no `packages/packages.adb`.

Evidence: `/home/corey/openmanet-1.10-artifacts/r5/`. It holds:
- `proposed/`: the APK `15_openmanet_custom_feeds`;
- `tests/`: the busybox and apk tests, with their output;
- `upstream-index/`: the upstream indexes, the version overlap and the live-feed evidence.

**Decisions.** All four were approved on 2026-12-20, as recommended (D-A2 option (b)).
- **D-A1:** write OpenMANET's two lines into `customfeeds.list`, replacing only packages-repo lines (A1). They stay visible and editable on LuCI's Software page, as 1.9's `customfeeds.conf` was. A user's own lines also survive upgrades, which they didn't on 1.9. (Not chosen: a separate `openmanet.list`, which apk reads but LuCI doesn't show.)
- **D-A2:** how to handle A5. Three options:
  - **(a)** Keep 1.9's behaviour and add a release note: install packages freely, but don't upgrade system packages with `apk upgrade` or LuCI's Updates tab; update with sysupgrade images.
  - **(b) Recommended.** A bsp-common first-boot script tags every upstream line in `distfeeds.list` with `@openwrt`. After that, no upgrade takes a package from upstream, so none can remove an OpenMANET or Morse patch. The cost: upstream-only packages install from the shell, as `apk add name@openwrt`. LuCI can't install them, and its Updates tab can show upstream versions that its Upgrade button won't apply. `distfeeds.list` belongs to base-files: after each sysupgrade it comes back from the image, and the script tags it again. **Corrected 2026-12-22 (step 31, OF-B):** the cost is larger. apk also skips tagged repositories when it looks for a dependency, so an OpenMANET or Morse package that needs an upstream package can't be installed either: 50 to 60 per board (5.2, OF-A). This decision is open again.
  - **(c)** Tag only the target and `base` lines, which hold netifd, wifi-scripts, hostapd, iwinfo and uhttpd. LuCI can still install upstream packages from `packages`, `luci` and `routing`. But an upgrade can still replace the OpenMANET/luci packages, including `halow.js` (M8), and `batctl-full`.
- **D-A3:** delete venice's stale `CONFIG_VERSION_REPO` (A6), so venice gets the same upstream feeds as the other boards.
- **D-A4:** replace `luci-app-opkg` with `luci-app-package-manager` in `openmanet_diffconfig`, and add the new page name to the theme rules (A3).

**Hardware tests (added to 4.10's list).**
20. On every board, after CI has published `packages-repo/25.12/`: `apk update` loads the two OpenMANET lines with no warning, and `apk add` installs a package from the `openmanet` feed.
21. The LuCI Software page loads and lists installed and available packages.

**Not verified yet.**
- apk on a device. The devices run the mbedtls build, except halowlink2, which runs the OpenSSL build since step 23 (corrected in step 31, BC-4). These tests used the host's OpenSSL build; 4.13 (K2) repeated the trust checks with an mbedtls build of the same source, on x86.
- HTTPS fetches of `25.12/`: it doesn't exist until CI publishes it, and where it will be stored is deferred (4.14).
- OpenMANET/luci: the LuCI behaviour above was read from upstream LuCI 25.12, which R9 rebuilds OpenMANET/luci on.

### 4.13 R6: APK signing key and CI signing

The question: how to make OpenMANET's production APK key, how 25.12 signs with it, and what CI must change to sign and publish with it. Checked on 2026-12-20 in the v25.12.7 tree, in the apk-tools 3.0.5 source, in the six boards' resolved configs, in the 1.10.0-dev workflows, and in GitHub's Actions documentation. The tests used the host apk 3.0.5 (OpenSSL), and a second apk 3.0.5 built with the mbedtls backend the way the device's `apk-mbedtls` is built. Every key in the tests was a throwaway key, and no private key was printed.

**Summary.**
- **One ECDSA P-256 key pair signs every OpenMANET package index.** The private key stays on openmanet-build and in one GitHub secret. The public key ships in bsp-common (4.12 A2).
- **25.12 signs the indexes, not the packages** (K1). The signed index still protects every package: apk refuses one that doesn't match it.
- **The devices' apk accepts these signatures** (K2). An mbedtls build made from the device's sources and options passed every test.
- **CI needs one new secret and one new step.** The step fails a release build that lacks the right key (K3). The 25.12 branch stops using the usign key, which does nothing there (K4).

**How 25.12 signs (v25.12.7).**
- **Key files.** `rules.mk` 295–297: `private-key.pem` and `public-key.pem` in the build root. Both are in `.gitignore` (v25.12.7 lines 24–25; 1.10.0-dev lines 23–24).
- **Throwaway pair.** `package/Makefile` 62–66 makes the pair only if the files are missing, and lines 82–93 make every package build wait for it. A key placed before `make` is used and never replaced.
- **Indexes.** `make` ends with `package/index` (top `Makefile` 133–134). It runs on every feed directory under `bin/packages/<arch>/` and on the target's `packages/` directory (`include/feeds.mk` 11–14). In each one, `package/Makefile` 128–147 runs `apk mkndx --sign private-key.pem`, which writes `packages.adb`, then writes `index.json` and `Packages.manifest`.
  - `--sign` is apk's `--sign-key` (`apk.c` 270, 285–292). apk accepts any unique prefix of an option name (`apk.c` 371–376, 418–419).
- **Packages.** `include/package-pack.mk` 593–608 makes each `.apk` with `apk mkpkg`, with no signing option.
- **Image.** `package/Makefile` 95–108 installs the image's packages from the merged index. It runs with `--keys-dir` set to the build root (`include/rootfs.mk` 46–52), and without `--allow-untrusted` because `CONFIG_SIGNED_PACKAGES=y`. So the image build checks the index signature against `public-key.pem`.
- **Device key.** base-files copies `public-key.pem` to `/etc/apk/keys/` (Makefile 123–129), unless `CONFIG_BUILDBOT` is set. `$(CP)` is `cp -fpR` (`rules.mk` 314), so the file keeps its mode.
- **usign.** In an APK build, base-files no longer makes `key-build` or `key-build.ucert`: that code is in the opkg branch (Makefile 130–147). An image gets a usign signature only if both files exist (`include/image-commands.mk` 91–100).
- **The six boards** (resolved configs):
  - all have `CONFIG_USE_APK=y`, `CONFIG_SIGNED_PACKAGES=y` and `apk-mbedtls=y`;
  - none sets `CONFIG_BUILDBOT` or selects `ucert`;
  - all have `MBEDTLS_ECP_DP_SECP256R1_ENABLED`. ECDSA, key and PEM parsing aren't board options, so they keep mbedtls's defaults, which are on (`package/libs/mbedtls/Makefile` 23–80 and 141–148). **Corrected in step 31 (BC-4):** since step 23 (`bb30c2b6`) halowlink2 has `apk-openssl=y` instead, and none of these mbedtls lines; the other five boards are as above.

**What CI does today (1.9.0-dev; 1.10.0-dev is the same).**
- `build-firmware.yml` 98–123: a release build writes the `USIGN_PRIVATE_KEY` and `USIGN_PUBLIC_KEY` secrets to `key-build` and `key-build.pub`. If they're missing, it prints a note and goes on with a throwaway key (104–107).
- `build-release.yml` 104–133: the publish job copies each board's `bin/targets/<target>/<subtarget>/packages/` and `bin/packages/<arch>/` to `packages-repo/24.10/` as built, signatures included. It signs nothing itself.
- Only bcm2711, halowlink2 and venice upload their arch packages. bcm2710 and ht-hd01-v2 have an empty `cpu_arch`, and raven isn't in the matrix. In the resolved configs:
  - bcm2710 and venice are both `aarch64_cortex-a53`;
  - ht-hd01-v2 and halowlink2 are both `mipsel_24kc`;
  - raven and bcm2711 are both `aarch64_cortex-a72`.

| # | Finding | Effect | New? | Fix | Where |
|---|---|---|---|---|---|
| K1 | 25.12 signs the package indexes, not the packages | A package is protected only through the signed index. Test 5: a package replaced after signing is refused ("ADB integrity error"), and so is a corrupted one ("file format is invalid or inconsistent"). Bytes added after a package's end are ignored, and the signed content installs. 4.12 wrongly said the build signs packages too | New (APK) | Correct 4.12 (done) | plan |
| K2 | Does the devices' `apk-mbedtls` accept P-256 index signatures? | Yes. The test apk was built from the device's apk 3.0.5 sources, its five OpenWrt patches and meson options, and mbedtls 3.6.8 with ekh-bcm2711's options. It gave the same results as the OpenSSL build in tests 1–9. It also accepted OpenWrt's own signed 25.12.7 base index with `openwrt-25.12.pem`, and refused it without the key | Closes 4.12's crypto question, on x86 | None | — |
| K3 | A release build without the secret goes on with a throwaway key | On 25.12 every device would refuse the published indexes: "UNTRUSTED signature", 0 packages (4.12 test 2) | No: same as today with usign | The new key step fails the build if the secret is missing or doesn't match bsp-common's public key | firmware CI |
| K4 | The usign key does nothing on 25.12 | APK builds don't sign indexes with usign. Images get a usign signature only with `key-build.ucert`, which nothing makes in an APK build. And no OpenMANET device checks image signatures: without `/usr/bin/ucert`, `fwtool_check_signature` returns 0 on 1.9 and 25.12 alike (`fwtool.sh` 1–10). No image has ucert, and no OpenMANET file sets `REQUIRE_IMAGE_SIGNATURE` | New (APK) | Stop writing `key-build` on the 25.12 branch. Keep the USIGN secrets for 1.9.x builds | firmware CI |
| K5 | A build root whose public key doesn't match its private key | The image step can't read the index: "unable to select packages" (test 6) | No | The key step makes `public-key.pem` from the secret, so the two always match | firmware CI |
| K6 | One index can carry several signatures | `apk mkndx` signs with every `--sign` key (`adb.c` 1334). A device that trusts any one of them accepts the index (test 7). A later key change can ship the new public key in firmware while indexes carry both signatures | No | None now | — |

**The key.**
- **Type.** ECDSA P-256, made with the same openssl commands as `package/Makefile` 62–66. OpenWrt's own `openwrt-25.12.pem` is the same type (test 1).
- **Making it.** `proposed/make-apk-key.sh` runs once on openmanet-build. It writes `~/.openmanet-keys/apk/openmanet-apk-private-key.pem` (mode 600) and `openmanet-packages.pem` (mode 644). It refuses to overwrite either, and prints only the public key and a fingerprint.
- **Loading it into GitHub.** The user runs `gh secret set APK_SIGNING_KEY -R OpenMANET/firmware < ~/.openmanet-keys/apk/openmanet-apk-private-key.pem`. `gh secret set` reads the value from standard input and encrypts it before sending (`gh secret set --help`), so the key is never shown.
- **The public key** is committed as bsp-common's `files/apk/keys/openmanet-packages.pem` (`proposed/bsp-common-Makefile.diff`; 4.12 A2). It can also be published in packages-repo, as `openmanet.pub` is for 24.10.
- **Backup.** Keep an offline copy of the private key. Devices trust only the keys in their image. If the key is lost, a firmware release must ship a new public key before packages can be signed again (K6).

**The proposed CI step** (`proposed/build-firmware-apk-key-step.yml`, for R12). It replaces `build-firmware.yml` 98–123 on the 25.12 branch and runs after "Configure build", once `feeds/openmanet` is checked out.
- It fails if `APK_SIGNING_KEY` is empty.
- It writes `private-key.pem` (mode 600) and makes `public-key.pem` from it (mode 644, like the build's own key).
- It fails unless that public key matches bsp-common's `openmanet-packages.pem` in `feeds/openmanet`.

**Tests** (`tests/apk-signing-test.sh`). The host apk signs. The device steps ran twice, with the OpenSSL apk and with the mbedtls apk, and gave the same results.

1. **Key format:** `EC PRIVATE KEY` and `PUBLIC KEY` PEM, P-256 (`prime256v1`), the same as `openwrt-25.12.pem`.
2. **The public key made again from the private key** is identical: this is the CI check.
3. **An index signed as `package/Makefile` signs it:** 3 packages.
4. **The same key twice in `/etc/apk/keys`** (base-files' `public-key.pem` and bsp-common's `openmanet-packages.pem`): the index loads and a package installs.
5. **A package changed after signing:**
   - replaced by another package with the same name, version and arch: "ADB integrity error";
   - one byte overwritten: "file format is invalid or inconsistent";
   - one byte added at the end: ignored, and the signed content installs.
6. **A build root whose public key doesn't match the signing key:** the image step fails with "unable to select packages". With the matching key it works.
7. **An index signed with two keys:** a device that trusts either key accepts it.
8. **A key file with no final newline:** signs and verifies.
9. **OpenWrt's own 25.12.7 base index for `aarch64_cortex-a72`:** 742 packages with `openwrt-25.12.pem`. Without the key: "UNTRUSTED signature", 0 packages.

**Tests of the CI step and the key script** (`tests/ci-key-step-test.sh`, using this host's OpenSSL 3.0.13 from Ubuntu 24.04, the release the workflow runs on).
- The key script writes the two files with modes 600 and 644, prints no private key, and refuses a second run.
- The step fails, with an error, in three cases: the secret is missing, it holds another key, or bsp-common has no key file.
- With the right key, given without a final newline, the step writes the two files. `public-key.pem` is identical to bsp-common's copy, and the build signs with the pair and installs from the index.

**For R12.**
- On the 25.12 branch, replace the usign step with the proposed step. Declare `APK_SIGNING_KEY` under `workflow_call` secrets and drop the USIGN ones there. The 1.9.x workflows keep theirs, for two reasons from GitHub's documentation:
  - a run uses the workflow file "present in the associated commit SHA or Git ref of the event";
  - a reusable workflow called as `./.github/workflows/...` is "from the same commit as the caller workflow".
- The publish job can keep copying each build's signed directories unchanged. Each of the three package architectures is built by two boards. If R12 merges two boards' packages into one directory, the publish job must rebuild and sign that index, and then it needs apk and the secret.
- Publish `openmanet-packages.pem` beside the 25.12 indexes (4.14).

Evidence: `/home/corey/openmanet-1.10-artifacts/r6/`. It holds:
- `proposed/`: `make-apk-key.sh`, `build-firmware-apk-key-step.yml` and `bsp-common-Makefile.diff`;
- `tests/`: `apk-signing-test.sh` with both outputs, `ci-key-step-test.sh` with its output, and `build-apk-mbedtls.sh` with the mbedtls options it applies.

**Decisions.** All five were approved on 2026-12-20, as recommended (D-K2 option (a)).
- **D-K1:** make the production key with `make-apk-key.sh` on openmanet-build, in `~/.openmanet-keys/apk/`, as the first port step. The user then loads it with `gh secret set` and keeps an offline copy.
- **D-K2:** where the key signs. Two options:
  - **(a) Recommended.** In the build: a release build gets the key in its build root, as it gets the usign key today, and the build signs every index itself (K5 guards the pair).
  - **(b)** Only in the publish job: builds use throwaway keys, and the publish job rebuilds and signs every index. The key never enters the long build, which runs code from many feeds. But the publish job then needs apk and a re-index step, and the published `index.json` files must be rebuilt too.
- **D-K3:** one secret, `APK_SIGNING_KEY`. CI makes the public key from it and checks it against bsp-common's copy. (Not chosen: a second secret for the public key, which could disagree with the first.)
- **D-K4:** the 25.12 branch stops writing `key-build` (K4). The USIGN secrets stay for 1.9.x builds.
- **D-K5:** a release build fails without the right key (K3).

**Hardware test (added to 4.10's list).**

22. On one board built by release CI: `/etc/apk/keys/public-key.pem` and `openmanet-packages.pem` are the same key, and test 20 passes.

**Not verified yet.**
- apk on the device itself: the mbedtls build ran on x86, not on ARM or MIPS.
- The CI step on GitHub: it was tested locally in bash, not in a workflow run.
- `gh secret set`: not run, because it changes the repository. The user runs it.

### 4.14 R12, part 1: package upload (storage deferred)

On 2026-12-20 the user deferred the GitHub Pages changes: they will choose a new storage system for the 25.12 packages. This section records what that storage must serve, the facts for the choice, and what blocks the first 1.10 release until it exists. On 2026-12-20, with R12 done, the user confirmed that the storage stays deferred. The rest of R12 is in 4.17.

**What a release publishes today.** `.github/workflows/build-release.yml` is the same on 1.9.0-dev and 1.10.0-dev.
- It runs for every pushed tag, and by hand (lines 6–15).
- Five boards build with `releasepackages: true`. raven isn't one of them (lines 18–76).
- Each build uploads its target directory and its whole `bin/packages/<arch>/` (every feed, not just `openmanet`) as artifacts kept for 1 day (`build-firmware.yml` 163–179).
- The `publish-packages` job (lines 78–146) checks out OpenMANET/packages-repo. For each target it runs `rm -rf packages-repo/24.10/targets/<target>/<subtarget>/packages` and copies the build's files in (lines 104–119). It does the same for `24.10/packages/<arch>` (lines 121–133). Then it commits and pushes (lines 135–146).
- The `release` job doesn't wait for it: its `needs:` lists only the five builds (line 150). It attaches only images and checksums to the GitHub release (lines 193–216).

**Why the 25.12 branch can't keep that job.** A tag pushed on the 25.12 branch runs that branch's copy of the workflow (4.13: a run uses the workflow file "present in the associated commit SHA or Git ref of the event"). Unchanged, the job would delete the 24.10 files in those directories and put 25.12's APK files in their place. 1.9.x devices read those directories: 1.9's `15_openmanet_custom_feeds` writes `https://openmanet.github.io/packages-repo/24.10/` lines for the `openmanet` feed and the target directory (packages `1.9.0-dev`, lines 34–38; `CONFIG_VERSION_NUMBER="24.10"` in `boards/common/general_diffconfig` line 7).

**packages-repo today** (GitHub API, 2026-12-20).
- It's public and served by GitHub Pages, and its default branch is `main`. The last push was on 2026-11-14.
- The published tree is 737.9 MB, all under `24.10/`. With its history, the repository is about 3.9 GB (3,929,761 KB).
- Devices use 272.1 MB of it: the `openmanet` feed directories and `targets/`. The rest is the other feeds that each build uploads.
- GitHub's documented limits: "Published GitHub Pages sites may be no larger than 1 GB". Source repositories have "a recommended limit of 1 GB". Deployments time out after 10 minutes, and bandwidth has a soft limit of 100 GB a month.
- Keeping 24.10 and adding only the parts of 25.12 that devices use comes to about 1,010 MB, using 24.10's sizes. That's over the limit if GitHub's GB is 10⁹ bytes, and 6% under it if it's 2³⁰ bytes.

**What the new storage must serve.**
- Static files over HTTPS. The device fetches with `uclient-fetch` and `libustream-openssl`, and checks the certificate against `ca-bundle` (all six boards, 4.13).
- For each board, under one base URL:
  - `<base>/25.12/packages/<arch>/openmanet/`: `packages.adb` and the `.apk` files;
  - `<base>/25.12/targets/<target>/<subtarget>/packages/`: `packages.adb` and the kmods.
- The indexes come signed from the build (D-K2 (a)), so the storage only holds files. `openmanet-packages.pem` goes beside them (4.13).
- The 24.10 files stay at `openmanet.github.io/packages-repo/24.10/`, the URL 1.9.x devices have.
- Size, measured on 24.10: about 272 MB for one release's used parts. Whether older 25.12 releases stay is part of the choice.
- The base URL is one line in the proposed `15_openmanet_custom_feeds` (`repo=`, line 12, R5 `proposed/`). D-A1 still holds; only that line changes.

**raven and ekh-bcm2711 can't share a target directory.** Both are `bcm27xx/bcm2711` with `aarch64_cortex-a72`, so both would publish to `targets/bcm27xx/bcm2711/packages`. Every kmod depends on its exact kernel build, `kernel=6.12.122~<hash>-r1` (`include/kernel.mk` 216). The hash is the md5 of the kernel config's `=y` and `=m` lines (`kernel-defaults.mk` 129). It was computed with v25.12.7's own steps (`kernel-defaults.mk` 104–130) on both boards' resolved configs (`tests/vermagic-compare.sh`):
- ekh-bcm2711: `5c11faafc383a5af81312da4210bc392`;
- raven: `728a4d2f843750e935c988ce2f1d445d`.

Four kmods are selected by only one board. Two of them set kernel options: raven selects `kmod-pps-gpio` (`CONFIG_PPS_CLIENT_GPIO=m`), and ekh-bcm2711 selects `kmod-rfkill` (`CONFIG_RFKILL_FULL=m`, `CONFIG_RFKILL_INPUT=y`, `CONFIG_RFKILL_LEDS=y`). The other two, `kmod-mm6108` and `kmod-trelay` (ekh-bcm2711 only), set none. The 13 kmods both boards select differ only in y or m, which `package-metadata.pl` treats alike (line 64).

The hash values come from the test tree's kernel configs, not the port's. The difference doesn't depend on them, because the two boards share every kernel config file. It matters only if raven joins the release, and it stays out (4.17, D-C1). Then either raven gets its own target directory, or the two boards select the same kmods. No other two boards share a target (resolved configs).

**Until the storage exists.** With no `25.12/` published, the two OpenMANET lines in `customfeeds.list` only warn on `apk update`, and the upstream lines still work (4.12 test 5). Hardware tests 20 and 22 wait for the storage.

**Not verified yet.**
- 25.12's package sizes: the estimate uses 24.10's.
- Whether GitHub's 1 GB means 10⁹ or 2³⁰ bytes.
- The two hashes from real builds: they were computed with the build's steps, not built.

Evidence: `/home/corey/openmanet-1.10-artifacts/r12/`. It holds:
- `evidence/`: the GitHub API answers (`repo.json`, `tree.json`) and `packages-repo-sizes.txt`;
- `tests/`: `vermagic-compare.sh` with its output.

**Decision.** D-P1 proposed deleting the `publish-packages` job on the 25.12 branch until the storage exists. The user rejected it on 2026-12-20: "No don't remove the job". The job stays, and it's updated when the storage is chosen.

**Release blocker.** Until that update, every run of `build-release.yml` on the 25.12 branch would overwrite the 24.10 packages. That includes a manual run and a release-candidate tag. The job has no `if:` condition (lines 78–82; the file's only `if:` is in the `release` job, line 159), and the workflow runs for every pushed tag (lines 6–15). No other workflow writes to packages-repo (`grep` of `.github/workflows/`). So before the first 1.10 tag or manual run of the release workflow, the job must write to the new storage, not to `24.10/`.

### 4.15 R9: OpenMANET/luci on 25.12

**Summary.** 1.9's LuCI isn't an OpenMANET fork of LuCI 24.10. It's Morse Micro's LuCI for OpenWrt 23.05.5, mirrored unchanged in OpenMANET/luci. OpenMANET's own Morse LuCI packages call functions that only Morse's LuCI has, so 25.12 needs Morse's changes on top of upstream LuCI 25.12. Morse has no 25.12 LuCI. Its newest, for OpenWrt 24.10.8, carries every 1.9 Morse change that upstream doesn't already have, and it merges onto 25.12 with about a third of the conflicts. Approved on 2026-12-20: a new OpenMANET/luci branch from `4574ce50` with Morse's 24.10.8 changes and one compatibility function (D-L1 to D-L3).

**What 1.9 runs.**
- Every firmware branch and tag pins luci `53e6515` in `feeds.conf.default`, with two exceptions: `codex/eu-mesh-channels` and tag `1.8-eu2-RC1` pin `9dc50bf`, and `6.6.102-bcm2711` pins `b8bc15b` (an upstream 24.10 commit).
- `53e6515` is the tip of MorseMicro/luci `mm/openwrt-23.05.5` (the same commit), and of OpenMANET/luci `mm-23.05`, the fork's default branch. It's upstream `openwrt-23.05` at `63ba3cba` (2024-09-20) plus 105 Morse commits. None of them is an OpenMANET commit.
- So 1.9 runs LuCI 23.05 with Morse's changes on OpenWrt 24.10.
- OpenMANET/luci's branches (clone, 2026-12-20) are `mm-23.05`, `24.10`, `24.10-mm-merge`, `main` and `codex/eu-mesh-channels`. None is for 25.12. This corrects 2.5, which listed three.
- OpenMANET/luci `24.10` holds 7 commits from 2025-12-22 to 2025-12-26 on top of `53e6515` ("Initial 24.10 commit" and five fixes). No firmware branch or tag pins it.

**Why 25.12 needs Morse's changes.** OpenMANET's LuCI packages call these functions, which Morse added to LuCI's base modules. Upstream LuCI 25.12 has none of them (`tests/api-check.sh`).

| Function | Morse file | Called by (packages `1.10.0-dev`) | 1.9 | Morse 24.10.8 |
|---|---|---|---|---|
| `L.resourceCacheBusted` | `luci.js` | `luci-lib-morseui`, `luci-app-morseconfig`, `luci-app-ekhwizards` | yes | yes |
| `clear`, `renderUpdate` | `form.js` | `luci-lib-morseui`, `luci-app-morseconfig`, `luci-app-ekhwizards` | yes | yes |
| `toggleS1gCountry` | `tools/widgets.js` | `luci-app-morseconfig` (`config.js` 517) | yes | yes |
| `getFrequencyUnit` | `network.js` | `luci-mod-home` (`index.js` 888) | yes | yes |
| `createCancellableHandlerFn` | `ui.js` | `luci-app-rangetest` | yes | yes |
| `halow.loadChannelMap` | `halow.js` | `luci-app-ekhwizards` (`landing.js` 57) | yes | **no** |

`luci-lib-morseui`, `luci-app-morseconfig`, `luci-app-ekhwizards` and `luci-mod-home` are selected on all six boards, from the OpenMANET feed. That feed comes first in `feeds.conf.default`, so its copies replace morse-feed's packages of the same names. The only morse-feed LuCI package a board selects is `luci-app-camera` (two boards), which uses none of these. This widens M8: `halow.js` is one of seven Morse functions OpenMANET's pages need.

**Morse's newer LuCI.** MorseMicro/luci has no 25.12 branch. The newest, `mm/openwrt-24.10.8` (`e54526d`, 2026-09-15), is upstream `openwrt-24.10` at `cac97ed` plus 168 Morse commits.
- It carries 97 of 1.9's 105 Morse commits by subject.
- Of the other eight, one is there under another subject (RAW, APP-2704), and 24.10.8 has 1.9's DH-group functions word for word (added by `eb961b3`).
- Five are already in upstream 25.12: DHCP lease-time validation, the openvpn missing-file fix, the statistics graphs fix, waiting for `luci-loaded` before a view renders (upstream's own code), and `batadv_vlan` (upstream's own version, `cd18b8ef`).
- The last, "Update base.pot", only changes a translation template, and templates aren't installed.
- So the patch policy drops none of 1.9's Morse changes: each is carried by 24.10.8 or already upstream (`evidence/1.9-commits-not-in-24.10.8.txt`). **Corrected 2026-12-21 (step 28):** that was too strong. Newer Morse commits in 24.10.8 change or remove six of them: the USB power save default (`e54526d`, APP-7672), Thin LMAC (`fc10e19b65`), the Chip ID field (`3326446b5b`), the EU/GB DCS and auto-only channel rules (`3535574`, `df21c0e`), the range of LuCI's mesh peer limit (1–10 becomes 1–20, `1f2130c2de`) and the 4.3 V FEM test (`946a952fb2`). Only the USB power save default changed what a 1.9 device does; OpenMANET/luci `f8559d4fd3` restores it. EU/GB is D-L3 and the Chip ID is L5. The others change nothing on 1.9's boards: dead options, a field that showed the System page's Notes text (L5; corrected in step 31, LU-3), a wider range that now admits the shipped limit of 20 (1.9's packages `1fd1718`, carried in `2d3b544`), and a FEM option those boards don't use.
- Morse's own OpenWrt 24.10.8 tree (MorseMicro/openwrt `mm/v24.10.8`) lists luci and morse-feed unpinned in `feeds.conf.default`, and its `morse_setup.sh` runs `scripts/feeds update -a`. So it fetches each repository's default branch: morse-feed `main`, and LuCI `mm/openwrt-23.05.5` (`53e6515`). Morse publishes no pinned pairing of a LuCI branch with morse-feed `main`.
- The other 71 commits in 24.10.8 are newer Morse work: native S1G support, AU channel schemes, region locking, channel test mode, EU/GB changes (below), S1G fields in `rpcd-mod-luci`, and `luci-app-ttyd` warnings.

**Merge test.** Each Morse change set was merged three ways onto `4574ce50`, from its own upstream base (`git merge-tree`; `tests/merge-test.sh`). Translation files are counted separately.

| Change set | Files Morse changes | Files that conflict | Conflict hunks | Largest |
|---|---|---|---|---|
| 1.9 (`mm/openwrt-23.05.5`) | 46 | 23 | 129 | `wireless.js` 70 hunks; one 731-line hunk in `widgets.js` |
| Morse 24.10.8 | 46 | 13 | 46 | `wireless.js` 17 hunks, 900 lines; `diagnostics.js` 6 hunks |

- With 24.10.8, the other 33 files merge cleanly, including the new `halow.js` and `luci-lib-chartjs-4`. The 13 to resolve are `wireless.js`, `diagnostics.js`, `channel_analysis.js`, `static.js`, `60_wifi.js`, `form.js`, `ui.js`, `network.js`, rpcd's `ucode/luci`, `30_wifi.js` (dashboard, not selected), `luci-mod-network/Makefile`, `flash.js`, and dockerman's `inlinevalue.htm`.
- 25.12 deleted dockerman's Lua views (`61ac48c5`, "luci-app-dockerman: drop Lua"). Morse's one-line edit there (password reveal, APP-3786) has nothing left to change. The same commit's `ui.js` part, which 25.12's dockerman uses, merges.
- Translations: 87 `.po` and `.pot` files conflict with 24.10.8. Of the Japanese files, only `base.po` and `ttyd.po` are in images (`luci-i18n-base-ja` and `luci-i18n-ttyd-ja`, on ekh-bcm2711 and ekh-bcm2710). Morse's Japanese `base.po` adds 138 translated Morse strings that 25.12 lacks and re-translates 783 upstream ones. `msgcat` merges it with 25.12's file, and the result passes `msgfmt -c` (`tests/po-merge-test.sh`).

**`halow.js` changed its interface.** 1.9's `halow.js` exports only `loadChannelMap`. 24.10.8's exports `loadChannels`, `loadOpClasses` and `isDisabledMeshCountry`.
- morse-feed `main`'s own LuCI apps already use the new functions. OpenMANET's `luci-app-ekhwizards` still calls `loadChannelMap` (`landing.js` 57), so with 24.10.8 alone its landing page would fail.
- Both versions read `/www/halow-channels.csv`, which morse-regdb links to its `channels.csv`. morse-regdb v2.15.0 (morse `main`) has the same CSV header as 1.9's v2.7.0, and the same 22 duplicate AU rows, so 1.9's `loadChannelMap` reads it the same way.

**What 24.10.8's code reads at run time.** Compared with 1.9's Morse code, 24.10.8's also reads the following. Each is present in 1.10, or the feature it enables stays hidden, as on 1.9.
- rpcd `switch_wifi_driver` method `status`: OpenMANET's `netifd-morse` has it, and `widgets.js` treats an error as "no data".
- `/usr/sbin/mesh11sd`: `openmanet_mesh11sd` installs it, so LuCI reports the `mesh11sd` feature. halowlink2 is on Morse's list of boards where 802.11s mesh is "beta" (`morse,halowlink2`). The flag only drives warnings in morse-feed's wizards, which no board selects.
- `/lib/firmware/morsemicro` (the `morse_native_s1g` feature): no package installs it, so native S1G options stay hidden.
- `/sys/module/morse/parameters/chan_test_mode` (channel test mode): neither the mm8108 2.2.3 nor the mm6108 2.2.2 driver source has it, so that tab stays hidden.
- `luci` methods `getLocaltime` and `setLocaltime` (`flash.js` time sync), bridge sysfs files and `logread`: standard on 25.12. **Corrected 2026-12-21 (step 28):** 25.12 renamed `getLocaltime` to `getUnixtime` (upstream `54432996bb`), so Morse's clock sync before a firmware upload (APP-5823) silently never ran. 1.9's `flash.js` had no time sync, so nothing was lost. OpenMANET/luci `db4fbbfa66` calls `getUnixtime`.

**EU and GB behave differently with 24.10.8.**
- 1.9 offers only automatic channel selection in EU and GB (`S1G_AUTO_ONLY_COUNTRIES` in `widgets.js`). Its `wireless.js` also refuses EU or GB unless smart_manager is installed with Dynamic Channel Selection (DCS) on (lines 757–763 and 790–792).
- 24.10.8 changes three things:
  - fixed channels are offered in every country ("remove ACS restrictions for EU", APP-7244, `df21c0e`);
  - EU and GB no longer require DCS (`3535574`, "remove EU/GB frontend DCS enforcement");
  - a "Use standard duty cycle" flag (`enable_auto_duty_cycle`) can be turned off in EU and GB, with a note to check local regulations (APP-5863, `d177c56`). OpenMANET's `netifd-morse` reads that option (`morse.sh`).
- Its new `isDisabledMeshCountry` lists EU and GB, but only morse-feed's own wizards and config page call it. OpenMANET's copies replace those, so mesh stays available in LuCI.
- OpenMANET's `9dc50bf` (branch `codex/eu-mesh-channels`, used by firmware tag `1.8-eu2-RC1`, not in 1.9.0-dev) changes the same `widgets.js` code. For an EU mesh it offers fixed channels, but only 1 MHz wide: "The duty-cycled EU mesh integration accepts only 1 MHz channels."

**Gateworks.** Its 25.12 feed (`884f236`, the branch tip) has no LuCI Morse code, so it offers no reference for this part.

**Not verified yet.**
- The merged branch hasn't been built or run. The 46 hunks are port work (after approval), followed by a build of every selected LuCI package on all six boards and hardware test 23.
- Whether the 71 newer Morse commits need parts of morse-feed `main` that OpenMANET's own package copies replace. The run-time reads above were checked; behaviour wasn't.
- The five fix commits on OpenMANET/luci `24.10` weren't compared with 24.10.8.

Evidence: `/home/corey/openmanet-1.10-artifacts/r9/`. It holds:
- `tests/`: `merge-test.sh`, `api-check.sh` and `po-merge-test.sh`, each with its output, and `pick2.sh` (commit-by-commit apply; it overstates conflicts, because a failed commit fails the commits after it);
- `evidence/`: the refs and merge bases, both commit lists, the conflict and hunk lists, the boards' selected LuCI packages, and `1.9-commits-not-in-24.10.8.txt`.

**Decisions.** All three were approved on 2026-12-20, as recommended (option (a) of each).
- **D-L1:** what the new LuCI branch is built from.
  - **(a) Recommended.** Upstream `openwrt-25.12` at `4574ce50` plus Morse's `mm/openwrt-24.10.8` commits, in a new OpenMANET/luci branch `25.12` that `feeds.conf.default` pins. It carries every 1.9 Morse change upstream lacks, has 46 hunks to resolve, and it's the Morse LuCI that morse-feed `main`'s own LuCI apps are written for (they call `loadChannels` and `isDisabledMeshCountry`).
  - **(b)** Upstream `4574ce50` plus 1.9's 105 commits from `mm/openwrt-23.05.5`. It keeps 1.9's LuCI behaviour exactly, but it has 129 hunks to resolve, and it leaves out Morse's newer fixes.
- **D-L2:** `halow.loadChannelMap` (needed with D-L1 (a)).
  - **(a) Recommended.** Keep 1.9's `loadChannelMap` in `halow.js`, beside 24.10.8's functions: an OpenMANET commit on the LuCI branch, so OpenMANET's pages stay unchanged.
  - **(b)** Change `luci-app-ekhwizards`' `landing.js` to `loadChannels`, as morse-feed `main` did (a packages change; LuCI packages take their version from git, so no PKG_RELEASE bump).
- **D-L3:** EU and GB channel rules (with D-L1 (a)).
  - **(a) Recommended.** Use Morse's 24.10.8 rules as they are, in line with D-M4 and D-S4, which follow Morse's EU changes. `9dc50bf` isn't in 1.9.0-dev, so it isn't ported unless you ask for it.
  - **(b)** Also port `9dc50bf`'s 1 MHz limit for EU mesh onto 24.10.8's `widgets.js`.
  - **(c)** Restore 1.9's automatic-only rule for EU and GB.

**Hardware test (added to 4.10's list).**

23. On every board, with D-L1 to D-L3 applied: the Morse config page, the wizard landing page, the Home page and Network > Wireless load with no console errors. The HaLow channel list matches the country and width, and a channel change saves and comes up. On ekh-bcm2711 and ekh-bcm2710, the Japanese UI shows the Morse strings translated.

### 4.16 R11: the Gateworks feed on 25.12

**Summary.** 1.9 pins the tip of the Gateworks feed's `24.10` branch. Its `25.12` branch has the same changes plus Gateworks' fixes for 25.12, and every Gateworks package a board selects builds in the v25.12.7 tree. Approved on 2026-12-20: pin the `25.12` tip, `884f236` (D-G1). One local problem came up: 24.10 and 25.12 builds on openmanet-build share one `dl/` folder, and one Gateworks source archive has the same name in both (D-G2).

**What 1.9 pins.** `feeds.conf.default` line 3 pins `d1d23cd` (2026-07-24). It's the tip of `Gateworks/gw-openwrt-packages` `24.10` (clone, 2026-12-20).

**The `25.12` branch.** Its tip is `884f236` (2026-07-27), still the tip on 2026-12-20. The two branches split at `ad238e7` (2026-01-15), and each carries its own copy of the later work (`tests/gw-branch-compare.sh`).
- Only `25.12` has `6b2c622` (tpm2-tss: `libftdi` to `libftdi1`) and `8fe8e34` ("updates packages for 25.12").
- Both have the same gsc-update v1.7 and expand-root-mmc changes (the same patch, by `git patch-id`), and their own commits for the mm8108-2.0.0 bump and the mm6108-2.0.1 driver.
- The two tips differ in 9 files:
  - `ftdi-usb-spi`: its source moves from `3c1df20` to `ce3f24b`, which adds Linux 6.12 and 6.18 support, and it gets a `PKG_MIRROR_HASH`;
  - the `PKG_MIRROR_HASH` lines of the two Morse driver recipes;
  - `nrc7292`: version `1.5.1.1`, and two patches dropped;
  - tpm2-tss's `libftdi1` dependency.

**What the boards use from it.** The selection is the same on 24.10 and 25.12, on all six boards (the resolved configurations of 4.8; `evidence/gw-selected-2512.txt`).

| Package | Boards | Selected by |
|---|---|---|
| `gsc-update`, `gwsoc` | venice in the image (`=y`); the other five as repository packages (`=m`) | venice `target_diffconfig` 101–102; `boards/common/kitchensink_diffconfig` 61–62 |
| `luci-app-gateworks` | venice (`=y`) | venice `target_diffconfig` 47 |
| `button-hotplug-gw` | all six (`=m`) | `kitchensink_diffconfig` 32 |
| `kmod-ftdi-usb-spi` | ekh-bcm2711, ekh-bcm2710, venice and raven (`=m`) | `boards/common/kmods_diffconfig` 52; halowlink2 and ht-hd01-v2 set it `=n` (`target_diffconfig` 31 and 30) |

- The feed's Morse packages (`hostapd_s1g`, `wpa_supplicant_s1g`, the mm6108 and mm8108 firmware and drivers, and `morse_cli`) are never installed. `openmanet_setup.sh` installs the OpenMANET feed first (lines 225–226), and it has source packages with the same names. That's the feed-order point in 4.10.
- No board selects anything else from the feed (`nrc7292`, `sterling-lwb*`, `tpm2-*`, `serialoverip`, `test-audio`, `expand-root-mmc`).

**Build test.** The five selected packages were built in the v25.12.7 test tree: bcm2711 toolchain (GCC 14.3.0, musl), kernel 6.12.122, Gateworks feed at `884f236` (`tests/gw-build-test.sh`).
- All five built. The only warnings were the known ones from other packages (aiohttp, unicam, `luci-lib-chartjs-4`) and none from Gateworks code.
- The packages: `button-hotplug-gw-1.apk`, `gsc-update-1.7-r2.apk`, `gwsoc-1.0-r1.apk`, `luci-app-gateworks-1.0-r1.apk` and `kmod-ftdi-usb-spi-6.12.122.1.0-r2.apk`. 4.6's version scan found none of them invalid.
- The 25.12 `ftdi-usb-spi` archive matches the feed's `PKG_MIRROR_HASH` (`50380d50…`).

**luci-app-gateworks.** It's a Lua controller (`admin/status/hardware`, which reads the GSC hwmon sensors) and an old-style status page include (`view/admin_status/index/gateworks.htm`). LuCI 25.12 (`4574ce50`) handles both the way 1.9's LuCI does (`evidence/luci-app-gateworks-check.txt`):
- the dispatcher still loads Lua controllers from `/usr/lib/lua/luci/controller/*/*.lua` through the Lua runtime (`dispatcher.uc` 362–385);
- the status page still includes `admin_status/index/*.htm` when the Lua runtime is installed (`admin_status/index.ut` 53–59, and `luaindex.htm` in `luci-lua-runtime`);
- the include's `XHR` and `String.format` still exist (`luci.js` 3501, `cbi.js` 843), and `luci.http` and `luci.util` are unchanged;
- venice's 25.12 configuration selects `luci-lua-runtime`, `ucode-mod-lua` and `luci-lib-base`, as on 24.10.

**bsp-venice** (OpenMANET feed, `boards/bsp-venice`). Its files still fit 25.12 (`evidence/bsp-venice-check.txt`).
- `venice-morse-fix` (START 08) disables morse-bundle's `morsechipreset` (START 09). On morse-feed `main`, Morse's `chipreset.sh` still unbinds the first `mmc_host`, and it still exits before rebinding when there's no `MM_RESET` line, so the fix is still needed. The script's path, the service name and the start order are unchanged. The only change since 1.9's `fc332b0` is that it no longer unloads `dot11ah`.
- `90_set_dvsf_profile` sets the `powersave` CPU governor: imx `config-6.12` has `CONFIG_CPU_FREQ_GOV_POWERSAVE=y`, as `config-6.6` does.
- `03_openmanet_eth` names 14 venice boards. All 14 are in v25.12.7's imx cortexa53 `02_network`, including `gateworks,imx8mp-gw82xx-2x`.
- Its dependencies exist on 25.12, and venice's 25.12 configuration selects `bsp-venice`. `kmod-hwmon-gsc` is defined the same way in `hwmon.mk`.
- `03_openmanet_wifi` is covered by D-S3 (4.11).

**Shared download folder.** On openmanet-build, the 25.12 test tree uses the same `dl/` as 24.10 builds (`/home/corey/firmware/dl`). 24.10 and 25.12 both call the ftdi-usb-spi source `ftdi-usb-spi-1.0.tar.zst` (the default name, from `PKG_NAME` and `PKG_VERSION`), but take it from different commits.
- The 25.12 build found the 24.10 archive, rejected its hash and replaced it.
- 24.10's recipe has no `PKG_MIRROR_HASH`, so a 24.10 build checks nothing and uses whatever archive is there (`include/download.mk` 68–78). After a 25.12 build, a 1.9.x build would quietly compile 25.12's ftdi-usb-spi source.
- The original 24.10 archive was rebuilt byte for byte (`32f1779e…`) and put back on 2026-12-20 (`tests/regen-ftdi-2410.sh`). 24.10 packs that source from a git checkout, and the result depends on the umask: 022 gives the original, and 002 gives `28d257a2…`.
- CI isn't affected. `build-firmware.yml` keys its `dl` cache on the board and the hash of `feeds.conf.default` (lines 69–73), so the 25.12 branch gets its own cache.

**Not verified yet.**
- The packages were built with the bcm2711 toolchain, not with venice's (imx cortexa53) or the MIPS boards'. The port builds all six boards.
- On hardware: the venice status page panel, `gsc-update`, `gwsoc`, and the SD card after boot (test 24).

Evidence: `/home/corey/openmanet-1.10-artifacts/r11/`. It holds:
- `tests/`: `gw-branch-compare.sh`, `gw-build-test.sh` (with the build logs) and `regen-ftdi-2410.sh`, each with its output, and `gw-selected.py`;
- `evidence/`: the boards' Gateworks packages, `luci-app-gateworks-check.txt`, `bsp-venice-check.txt`, and the 25.12 ftdi-usb-spi archive.

**Decisions.** Both were approved on 2026-12-20, as recommended (D-G2 option (a)). D-G2 was applied to the 25.12 test tree the same day: it now has its own hard-linked download folder (since 2026-12-20 at `/home/corey/dl-25.12`, outside the session scratchpad), which holds the 25.12 ftdi-usb-spi archive, while `/home/corey/firmware/dl` keeps the 24.10 one.
- **D-G1 (recommended):** pin the Gateworks feed at `884f236fe4608ee9ccd0ff07e898be0ba9a09584`, the tip of its `25.12` branch, in `feeds.conf.default` (in the port's feeds commit).
- **D-G2:** the shared download folder on openmanet-build.
  - **(a) Recommended.** Give 25.12 builds their own download folder. CI needs no change. Copying the 4.0 GB folder costs disk (12 GB free on 2026-12-20). A hard-linked copy (`cp -al`) costs nothing at first, and it's safe on openmanet-build: each build's `tmp/` is on the same filesystem as `dl/`, and the build moves new downloads into place with a rename (`download.pl` 253, `dl_github_archive.py` 285, `include/download.mk` rawgit `mv`).
  - **(b)** Keep one shared folder. Each tree then replaces the other's ftdi-usb-spi archive whenever it builds that package, and 24.10 builds don't notice.

**Hardware test (added to 4.10's list).**

24. On venice: Status > Overview shows the Gateworks Hardware panel with the board temperature and voltages; `gsc-update` and `gwsoc` run; after a boot from microSD and one from eMMC, the storage is still mounted and `/morse/scripts/chipreset.sh` holds the VENICE stub; HaLow comes up.

### 4.17 R12, part 2: CI workflows on 25.12

**Summary.** The 25.12 branch's CI needs one change to build and release: 4.13's APK key step replaces the usign step. Everything else the release workflow reads keeps its path and name on 25.12: the output folders, the image names, `sha256sums` and the `dl` cache key. Two gaps that 1.9 already has came up. The published feeds lack 19 packages that three boards build, and 5 of them can't be installed (C5). Two PR workflows don't watch files their boards are built from (D-C2). Approved on 2026-12-20: raven stays out of the release and PR workflows, as in 1.9 (D-C1 (b)); the PR workflows watch every file the setup script reads (D-C2); the CI commit keeps 1.9's set of CI files (D-C3); and the release branch is `25.12` (D-C4). Checked on 2026-12-20 against the v25.12.7 tree, the 1.10.0-dev workflows, OpenWrt's shared workflows (`openwrt/actions-shared-workflows` at `1c2c7d9`), GitHub's read-only API for OpenMANET/firmware, and the upload-artifact documentation. Nothing ran on GitHub, because everything stays local until review.

**What CI has today** (1.10.0-dev is the same as 1.9.0-dev).
- OpenMANET's own workflows: `build-firmware.yml` (one board's build, called by the others), `build-release.yml` (tags and manual runs), and `build-pr-<board>.yml` for ekh-bcm2710, ekh-bcm2711, halowlink2, ht-hd01-v2 and venice.
- Upstream OpenWrt workflows, which call `openwrt/actions-shared-workflows@main`: `kernel.yml` (rewritten by OpenMANET to check the five shipping targets), `toolchain.yml`, `tools.yml`, `push-containers.yml`, `formal.yml`, `labeler.yml`, `label-kernel.yml`, `label-target.yml`, `issue-labeller.yml` and `github-release.yml`.
- Run history (`evidence/actions-runs.txt`, `evidence/build-durations.txt`): the last release run on `24.10` (run 43523787447) took 80 to 124 minutes per board, and raven's one test build took 127 minutes. The build job's timeout is 240 minutes (`build-firmware.yml` line 44).

| # | Finding | Effect | New? | Fix | Where |
|---|---|---|---|---|---|
| C1 | A release build writes a usign key (`build-firmware.yml` 98–123), and the workflow declares the two USIGN secrets (32–38) | The usign key does nothing on 25.12 (4.13 K4), and a build without it goes on with a throwaway key (K3) | New (APK) | 4.13's key step, unchanged, and the `APK_SIGNING_KEY` secret (D-K2 to D-K5, approved) | `build-firmware.yml` |
| C2 | The key step is gated on `releasepackages`, the same input that uploads packages | An images-only release build would get a throwaway key, and test 22 would fail on it | New | None: every release build uploads packages, so the step keeps 4.13's condition. A separate input would be needed only for an images-only raven build (D-C1 (a), not chosen) | — |
| C3 | raven isn't in `build-release.yml` and has no PR workflow | 1.9 releases ship no raven image. A one-off workflow on the branch `test/1.9.0-dev-raven-115` built it once (run 48865574964, success) | No | None: raven stays out, as in 1.9 (D-C1 (b)). Its 25.12 build is checked by the port's local board builds (sign-off) | — |
| C4 | Artifact names must be unique within a run. Since upload-artifact v4, "uploading to the same artifact via multiple jobs is not supported" (its README). raven has ekh-bcm2711's target and package architecture | With `releasepackages`, raven would upload a second `packages-targets-bcm27xx--bcm2711` and a second `packages-arch-aarch64_cortex-a72`, and the run would fail. Today ekh-bcm2710 and ht-hd01-v2 avoid this with an empty `cpu_arch` (`build-release.yml` lines 39 and 63) | No | None while raven stays out of the release (D-C1 (b)). Its kmods couldn't share ekh-bcm2711's directory either (4.14) | — |
| C5 | Only one board per package architecture uploads `bin/packages/<arch>/`: ekh-bcm2711, halowlink2 and venice | The published feeds lack 19 openmanet-feed packages that ekh-bcm2710 (15), ht-hd01-v2 (3) and raven (1) build. 5 are offered on ekh-bcm2710 as installable packages (`=m`), so they can't be installed: `adsbtocot`, `mm6108-firmware`, `python3-aircot`, `python3-pytak` and `python3-websockets10`. The other 14 are in the images, so apk can't update them. **Corrected in step 31 (BC-3):** now 25 (21, 3 and 1); 11 are offered on ekh-bcm2710: the five above and the aiohttp stack (6) | No: the same on 1.9 today. None of the 19 is in packages-repo's `24.10/` (file list of 2026-12-20) | With the storage update (4.14). Not decided now | publish job |
| C6 | `openmanet_setup.sh -b <board>` reads `boards/common/*_diffconfig` for every board (line 279) and applies `patches/<board>/*.patch` (lines 132–150) | The ht-hd01-v2 and venice PR workflows don't watch `boards/common/**`, and none watches `patches/<board>/**` or `scripts/openmanet_setup.sh`. A pull request that changes only those files builds nothing | No | D-C2 | `build-pr-*.yml` |
| C7 | The stock import brings 25.12's own CI files, and drops two that 1.9 has | See "Upstream CI files" below | New | D-C3 | `.github/` |
| C8 | `kernel.yml`, `toolchain.yml`, `tools.yml` and `push-containers.yml` skip pushes to `24.10`, OpenMANET's default branch (upstream skips `master`) | On the 25.12 branch's copy, the entry that counts is that branch's own name, because a push runs the workflow files of the pushed commit (4.13). The branch has no name yet | New | D-C4 | the four workflows |

**What keeps its path and name on 25.12.** The release workflow copies files by path and by glob. Each was checked in the v25.12.7 tree.
- Output folders: `bin/targets/<target>/<subtarget>/` and its `packages/` (`rules.mk` 150–151 and 180, the same in both trees), and `bin/packages/<arch>/<feed>/` (`include/feeds.mk` 11–14). Each package folder gets a signed `packages.adb`, an `index.json` and a `Packages.manifest` (`package/Makefile` 128–147).
- Image names: OpenMANET's device recipes set their own `IMAGE_PREFIX` and `DEVICE_IMG_NAME` (bcm27xx image `Makefile` 271–272 and 285–286; `mt76x8.mk` 303–304; imx `cortexa53.mk` 92–93). The recipes carry to 25.12 (4.4), and 25.12's `include/image.mk` still names images through `DEVICE_IMG_NAME`, with the same `.gz` rule (lines 498–500 and 769–774).
  - So the names keep 1.8.1's form, for example `openmanet-1.8.1-rpi4-mm6108-sdio-squashfs-sysupgrade.img.gz` and `openmanet-1.8.1-halowlink2-mm8108-squashfs-sysupgrade.bin` (`evidence/releases-assets.txt`).
  - The globs `*.img.gz` and `*sysupgrade.bin` still match them (`build-firmware.yml` 147–148; `build-release.yml` 211–212 and 259–260).
  - raven's image in its test run, `openmanet-1.9.0-raven-mm8108-usb-squashfs-sysupgrade.img.gz`, matches `*.img.gz` and no other board's name (`evidence/raven-run-48865574964-images.txt`).
  - New in 25.12: venice, which sets `CONFIG_TARGET_ROOTFS_TARGZ=y`, also gets a per-device `rootfs.tar.gz` (`include/image.mk` 908–910). It matches none of the globs, so the release doesn't change.
- `sha256sums`: the top `Makefile` is the same in both trees (the `checksum` target, lines 114–115), and so is the `sha256sums` macro (`rules.mk` 495–498 on 25.12).
- The `dl` cache key is the board plus the hash of `feeds.conf.default` (line 74), with no `restore-keys`. 25.12's `feeds.conf.default` changes every pin (D-G1 alone changes one), so a 25.12 run never restores a 24.10 cache.
- Host packages: 25.12's `include/prereq-build.mk` asks for nothing new. Its changes from the fork's only accept more tool locations (`gcp`, `gseq`, `grealpath`, `gstat` and `ginstall` from the build's own tools) and `python3.13`, and fix a typo. openmanet-build runs Ubuntu 24.04 LTS, like the runner (`runs-on: ubuntu-24.04`, line 43), and it has every package the workflow installs (lines 63–67).

**The shared OpenWrt workflows.** For a branch that isn't named `openwrt-NN.NN`, `reusable_build.yml` takes `main` as the base branch (lines 104–125). So `kernel.yml` builds with `ghcr.io/openwrt/tools:latest` and OpenWrt's snapshot toolchain: GCC 15.3.0 in the run of 2026-12-19, where all five targets passed (run 50415038062; `evidence/kernel-run-50415038062-container.txt`). The 25.12 branch gets the same. The firmware itself is built by `build-firmware.yml`, with the tree's own toolchain.

**Upstream CI files** (the file lists are in `evidence/gh-*.txt`).
- OpenMANET's changes to upstream's 24.10 files, which the CI commit re-applies:
  - it added its 7 workflows, and removed `FUNDING.yml`, `coverity.yml` and `packages.yml`;
  - it rewrote `kernel.yml`, and changed `formal.yml` (`post_comment: false`, job permissions), the `branches-ignore` of four workflows (C8), and the PR and issue templates.
  - Upstream didn't change the templates or `workflows/scripts/` in 25.12, so OpenMANET's versions apply as they are.
- What 25.12 changes upstream: it adds `build-pr-profile.yml`, `llm-review.yml`, `llm-review-rules.md` and `formalities.json`, and removes `formal.yml` and `labeler.yml`. `kernel.yml` gains a manual trigger and a per-event concurrency group, `github-release.yml` moves to checkout v6 and action-gh-release v3, and `.github/labeler.yml` lists new targets.
- What those files would do in OpenMANET's repository:
  - `llm-review.yml` runs only when the repository owner is `openwrt`, and so does Coverity;
  - `build-pr-profile.yml` builds a stock OpenWrt profile named in a pull request's text, not an OpenMANET board;
  - `packages.yml` builds every core package for two targets OpenMANET doesn't ship (malta/be and x86/64), on pushes and pull requests that touch `package/**`, `include/**` and other core paths. Only its cache upload is limited to OpenWrt;
  - no file in `openwrt/actions-shared-workflows` reads `formalities.json` or `llm-review-rules.md` (`grep`, at `1c2c7d9`).
- `labeler.yml` is upstream's 24.10 file, unchanged by OpenMANET. It has failed to start on all 23 runs since 2026-12-05, and it last ran on 2026-12-01. That happens on 1.9 and isn't caused by 25.12; the cause wasn't looked into.

**The port's CI commit** (approved; files in `proposed/`, one diff in `ci-commit.diff`).
- `build-firmware.yml`: the `APK_SIGNING_KEY` secret in place of the two USIGN secrets, and 4.13's key step, unchanged, in place of the usign step.
- `build-release.yml` doesn't change. Its `publish-packages` job stays until the storage update, and that update still blocks the first 1.10 release (4.14).
- The five PR workflows (D-C2): each also watches `patches/<board>/**` and `scripts/openmanet_setup.sh`, and the ht-hd01-v2 and venice ones also watch `boards/common/**`.
- D-C3: OpenMANET's workflows, edits and removals (`FUNDING.yml`, `coverity.yml`, `packages.yml`) are re-applied, and its `formal.yml` is kept. `build-pr-profile.yml`, `llm-review.yml`, `llm-review-rules.md` and `formalities.json` are removed, and `labeler.yml` isn't restored.
- D-C4: `kernel.yml`, `toolchain.yml`, `tools.yml` and `push-containers.yml` skip pushes to `25.12` instead of `24.10`.
- `kernel.yml` keeps upstream's two 25.12 changes, a manual trigger and a per-event concurrency group: OpenMANET's rewrite is merged onto 25.12's file. Corrected during the port (step 21): `proposed/kernel.yml` was made from 1.9's file and would have dropped them.
- No change: `kernel.yml`'s targets, the PR workflows' inputs, the cache step, the artifact steps and the release job's globs.
- Before the first release run on the 25.12 branch, the user loads `APK_SIGNING_KEY` (D-K1). The USIGN secrets stay for 1.9.x builds.

**Tests** (`tests/`).
- `check-workflows.py` reads the CI commit's files (and the current `build-release.yml`) and checks that:
  - every call of `build-firmware.yml` passes declared inputs of the right type;
  - every `needs` names a job;
  - the key step's condition, secret and place are 4.13's, and no usign line is left;
  - no two artifacts in a release run share a name: 13 names, no duplicates;
  - each PR workflow watches the four paths for its board, and the four upstream workflows skip `25.12`.
  - Its negative test gives ekh-bcm2710 venice's `cpu_arch` and drops `patches/venice/**`, and it reports both.
- The key step was compared with 4.13's tested step (`r6/proposed/build-firmware-apk-key-step.yml`): its 21 lines are identical.
- `arch-feed-gap.py` lists, for each board whose packages aren't uploaded, the openmanet-feed packages it builds that the uploading board doesn't. It gives the same result from 24.10's and 25.12's resolved configurations. `arch-feed-gap-live.txt` looks each one up in packages-repo's file list: 0 of 19 are there.

**Not verified yet.**
- Any run on GitHub, since nothing was pushed. The first push of the 25.12 branch will show whether the runner's package list is enough for 25.12's packages, and how the build times compare with the 240-minute timeout.
- actionlint wasn't run: auto mode blocked building it on openmanet-build. The files were checked with PyYAML and `check-workflows.py` instead.
- 25.12's image names from a real build: they come from reading the recipes. The board builds in the port will show them.
- Why `labeler.yml` fails to start.

Evidence: `/home/corey/openmanet-1.10-artifacts/r12/`. It holds:
- `proposed/`: the CI commit's `build-firmware.yml`, five PR workflows and four upstream workflows, and `ci-commit.diff`;
- `tests/`: `check-workflows.py` with its two outputs, and `arch-feed-gap.py` with its outputs;
- `evidence/`: the `.github` file lists, the GitHub run history and build times, the kernel run's container and toolchain, raven's test image, the 1.8 release asset names, the raven test workflow, and the `reusable_build.yml` excerpt.

**Decisions.** All four were approved on 2026-12-20: D-C1 option (b), and D-C2 to D-C4 as recommended (option (a)).
- **D-C1:** raven in CI.
  - **(a) Recommended.** Add raven to `build-release.yml` as an images-only release build (`release: true`, `releasepackages: false`), have the `release` job wait for it, and add `build-pr-raven.yml`. Its images then get the production key. Its packages wait for the storage update, which must also give raven its own target directory or make the two boards' kmods match (4.14).
  - **(b) Chosen.** Keep raven out of the release and PR workflows, as in 1.9.
- **D-C2:** PR path filters.
  - **(a) Recommended.** Each board's PR workflow also watches `boards/common/**`, `patches/<board>/**` and `scripts/openmanet_setup.sh`, which the setup script reads for that board.
  - **(b)** Keep 1.9's filters.
- **D-C3:** upstream's CI files.
  - **(a) Recommended.** Re-apply OpenMANET's changes (its workflows, its edits and the three removals), keep OpenMANET's `formal.yml`, and remove 25.12's four new files, as 1.9 removed `coverity.yml`, `packages.yml` and `FUNDING.yml`. `labeler.yml` goes, because upstream dropped it.
  - **(b)** Keep upstream's 25.12 files as imported, and add OpenMANET's changes on top.
- **D-C4:** the name of the 25.12 release branch.
  - **(a) Recommended.** `25.12`, like `24.10`, and like the OpenMANET/luci (D-L1) and Gateworks 25.12 branches. Its four workflows then skip pushes to `25.12`.
  - **(b)** Another name, which the four workflows then list.

### 4.18 Non-Morse packages the OpenMANET feed overrides (found during the port)

**Summary.** The plan covered the OpenMANET feed's Morse, Gateworks and `iwinfo` packages, but not ten others with the same names as packages in 25.12's packages and routing feeds. `openmanet_setup.sh` installs the openmanet feed first, so OpenMANET's recipes replace 25.12's. Five are older than 25.12's, two are the same and three are newer. One real defect came up: the avahi override lacked the five CVE fixes that 24.10's avahi carries, so 1.9 already ships avahi without them. It is fixed (packages `b3b67ea`). Checked on 2026-12-20: `PKG_NAME` in OpenMANET/packages `1.10.0-dev` against the pinned packages (`68f46d5b`) and routing (`bfe1c69`) feeds; every one resolves to `package/feeds/openmanet/` in the setup runs, and the board columns come from the six boards' resolved configs. Step 29 (2026-12-21) moved golang, tailscale and gpsd to 25.12's versions at your request; as you chose on 2026-12-21, node stays as in 1.9 and step 30 moved avahi to 25.12's version (below).

| Source | OpenMANET | 25.12 | On the boards |
| --- | --- | --- | --- |
| golang1.26 | 1.26.12 (1.26.4 before step 29) | 1.26.12 | Host Go compiler for every Go package but tailscale, including openmanetd and mediamtx, and the packages feed's Go packages |
| golang1.27 | 1.27.5 (added in step 29) | 1.27.5 | Host Go compiler for tailscale |
| node | 20.20.0 (kept as in 1.9) | 22.23.4, for the build machine only | Not selected, and not built by CI |
| avahi | 0.9_rc5 (0.8-r9 before step 30, r8 before `b3b67ea`) | 0.9_rc5 | All six: `avahi-dbus-daemon`, `avahi-utils`, `libavahi-client`, `avahi-daemon-service-http` and `-ssh` (`boards/common/openmanet_diffconfig`) |
| tailscale | 1.106.4 (1.94.1 before step 29) | 1.106.4 | All but ht-hd01-v2 |
| gpsd | 3.26.1 (3.25 before step 29) | 3.26.1 | ekh-bcm2711, ekh-bcm2710, raven, venice |
| golang | `GO_DEFAULT_VERSION` 1.26 | the same | The `golang/host` package that Go packages build-depend on, and the Go build files OpenMANET's Go packages include |
| golang-bootstrap | 1.24.13 | the same | Bootstrap compiler for golang1.26 and golang1.27 (`GO_BOOTSTRAP_VERSION:=bootstrap`) |
| alfred | 2025.5 | 2025.4 (routing) | All six |
| batctl | 2026.4 | 2025.4 (routing) | All six (`batctl-full`) |
| batman-adv | 2026.4 | 2025.4 (routing) | All six (`kmod-batman-adv`) |

**avahi: fixed during the port.** The OpenMANET recipe is 24.10's avahi 0.8-r8 recipe plus a `libavahi-compat-libdnssd` package and OpenMANET's own `avahi-daemon.conf` (`allow-interfaces=br-ahwlan`, `enable-reflector=yes`, `publish-workstation=yes`, `use-iff-running=yes` and an explicit `enable-dbus=yes`). Its other files and its patches 010–205 are byte-identical to 24.10's. 24.10 then moved to 0.8-r9 by adding `300-CVE-2023-38469` to `304-CVE-2023-38473`, and the override never took them:
- CVE-2023-38469: reject overly long TXT resource records;
- CVE-2023-38470: ensure each label is at least one byte long;
- CVE-2023-38471: extract the host name with `avahi_unescape_label()`;
- CVE-2023-38472: make sure there is rdata to process before parsing it;
- CVE-2023-38473: derive the alternative host name from its unescaped version.

Packages `b3b67ea` copies the five patches unchanged from 24.10 and sets `PKG_RELEASE` 9. Built on 25.12.7 (aarch64): all 14 patches apply with no offset or fuzz, the compiled source has the fixes, and `avahi-dbus-daemon`, `avahi-utils`, `libavahi-client`, `libavahi-dbus-support`, `libavahi-compat-libdnssd` and the two service packages build as 0.8-r9. No compiler warning falls inside a patched hunk. Step 30 replaced this recipe with 25.12's 0.9_rc5, which has all five fixes upstream (below).

**Updated in step 29 (your decision of 2026-12-21: "Update them").** Each recipe now starts from 25.12's and keeps OpenMANET's own changes, and 1.9's behaviour:
- **golang** (packages `edcc217`): `lang/golang` is now byte-identical to 25.12's. OpenMANET had no changes of its own: its files were upstream's (openwrt/packages `7fe08b4652`, Go 1.26.4, and for one test script the earlier `021d62d58f`), and everything that differed came from 25.12 (the newer Go, golang1.27, three fixes in `golang-version.mk`, the test scripts, a README and a version-bump script). golang1.27 is added because tailscale 1.106.4 needs Go 1.27.4 or later (its `go.mod`). The default Go stays 1.26.
- **tailscale** (packages `c93553a`): 25.12's recipe, with OpenMANET's stripped binary (`-s -w`), `log_stderr '0'` and 1.9's init script. Two upstream changes are left out so that tailscale behaves as in 1.9: the update feature stays built in (25.12 adds `ts_omit_clientupdate`, openwrt/packages `5d6ecf4803`), and client logs still go to log.tailscale.com (25.12 sets `TS_NO_LOGS_NO_SUPPORT=true`, `f910f7ec75` and `35c074cc0b`). The mipsle `upx` step is kept as it was; it has never run, in 1.9 or now, because `$(GOARCH)` is empty where it is used. The new binary is larger: on halowlink2 it leaves 13 free erase blocks for `rootfs_data` instead of 27 (SP-2).
- **gpsd** (packages `6c85d16`): 25.12's recipe, with OpenMANET's build changes (pps-tools for kernel PPS, the `scons.mk` path, the sysroot) and OpenMANET's init script and config, unchanged. New from 25.12: libgps ABI 31, `gpsd-utils` (`gpsdctl`) as a gpsd dependency, `gps2udp` in gpsd-clients, and `/etc/gpsd/device-hook`. Not taken: 25.12's `50-gpsd-migrate-device`, which moves `gpsd.core.device` into a list that OpenMANET's init script and the bsp-bcm271x and bsp-raven `gpsboard` scripts don't read, so GPS would stop after an upgrade. Patch `0002-ncurses6_detection` is dropped because gpsd 3.26.1 already detects `ncursesw6-config`. One new compiler warning, `net_ntrip.c:287` (`-Warray-bounds`), is a false positive in upstream code: each read is limited to `buf_avail - 1` bytes, so the buffer index never passes 511.

**node: kept as in 1.9 (your choice (a) on 2026-12-21).** 25.12's node 22.23.4 recipe only provides Node for the build machine, from Node's prebuilt binaries (`PKG_HOST_ONLY`, openwrt/packages `853ea061b8`, issue 26078). OpenMANET's recipe (24.10's, moved to 20.20.0, with OpenMANET's own `999-llhttp-neon.patch`) also builds the device packages `node` and `node-npm`, but 1.9 never builds them: no board or extras config selects them, CI runs `openmanet_setup.sh -i -b <board>` without extras, and nothing in the OpenMANET feed depends on them. Only someone who builds their own firmware and selects them gets them. Node 20 reached its end of life on 2026-04-30 (Node.js release schedule). 1.9's recipe still builds on 25.12: the 25.12.7 test tree built `node` and `node-npm` 20.20.0 for aarch64, with all 11 patches applying cleanly.
- **(a) Chosen (recommended).** Keep 1.9's recipe: nothing changes for the boards, CI or the package repository, and a self-built firmware can still include Node 20, which no longer gets security fixes.
- **(b)** Use 25.12's recipe (remove the override): Node 22 for the build machine, and `node` and `node-npm` can no longer be selected. OpenMANET's `999-llhttp-neon.patch` would go with it; it only matters when Node is built for ARM devices.
- **(c)** Port the device build to Node 22: large, and upstream stopped building Node for devices after it made about a third of its build-server runs time out (`baba458d52`).

**avahi: updated in step 30 (your choice (a) on 2026-12-21).** Packages `b1ed72c` replaces the recipe with 25.12's `libs/avahi` (0.9_rc5-r1, packages `68f46d5b`) and keeps OpenMANET's two changes: its `avahi-daemon.conf`, unchanged, and the `libavahi-compat-libdnssd` package. Checked:
- **Patches.** 25.12 carries `010-pkgconfig`, the same as 24.10's, and `020-no-po-subdir`; both apply with no offset or fuzz. 24.10's other 13 patches are already in 0.9-rc5. Nine reverse-apply cleanly (`100`, `200` to `205`, `300` and `301`). The CVE-2023-38471, -38472 and -38473 fixes (`302` to `304`) are upstream `894f085f40`, `b024ae5749` and `b448c9f771`, later reworked by `b675f70739` and `2d03a91b9d`, and the code still has their checks. `020-revert-runtime-dir-systemd-change` is not needed, because 0.9-rc5 puts its runtime directory under `${localstatedir}/run`, so the socket stays `/var/run/avahi-daemon/socket`. 0.9-rc5 also has fixes that 0.8-r9 lacks, such as CVE-2024-52615 (`4e2e1ea090`) and CVE-2026-34933 (`0be89b6bb5`).
- **Configuration.** 0.9-rc5 reads all 18 keys of OpenMANET's `avahi-daemon.conf`, in the same sections. This matters because avahi-daemon exits at startup on an unknown key (`load_config_file()` in `avahi-daemon/main.c`, as in 0.8).
- **User.** 25.12 runs the daemon as user `avahi` (uid and gid 105) instead of `nobody`, with a D-Bus policy for that user, and the images have the user and group. After a sysupgrade that keeps settings, the restored `/etc/passwd` and `/etc/group` come from the old firmware and lack them; preinit's `missing_lines` (`80_mount_root`, the same as 1.9's) adds them back from the new image. The id is free: in 1.9 only avahi's own `avahi-nodbus-daemon` package uses 105, the ids that packages pick for themselves start at 32768, and the released 1.8.0 and 1.8.1 images use neither uid nor gid 105.
- **`libavahi-compat-libdnssd`.** No board selects it, as in 1.9. It now conflicts with `libavahi-nodbus-support`, like 25.12's other D-Bus packages, and `PKG_CONFIG_DEPENDS` makes selecting it reconfigure avahi. Tested in the 25.12.7 test tree: without that line, switching the package on in a tree already built without it stopped at the staging step (`cp: cannot stat …/libdns_sd*`); with it, avahi was reconfigured and `libdns_sd.so.1` was built and packaged.
- **Libraries.** The sonames are unchanged (`libavahi-common.so.3`, `libavahi-core.so.7`, `libavahi-client.so.3`), and only avahi's own programs and libraries link them, as in 1.8.1.

**alfred, batctl and batman-adv** are newer than 25.12's and **golang-bootstrap** is the same; they stay as they are.

## 5. Port progress

The whole plan was approved on 2026-12-20, and the port started the same day. Each step is a local commit on firmware `1.10.0-dev` unless it says otherwise. Nothing is pushed.

| Step | What | Result |
|---|---|---|
| 1 | D-K1: make the production APK key on openmanet-build | Done 2026-12-20. ECDSA P-256 key in `~/.openmanet-keys/apk/` (private key mode 600, never printed). Public key `openmanet-packages.pem`, SHA-256 fingerprint `bc1071e5de5b5312`. **Open for the user:** load it with `gh secret set APK_SIGNING_KEY -R OpenMANET/firmware < ~/.openmanet-keys/apk/openmanet-apk-private-key.pem`, and keep an offline copy. |
| 2 | Import stock v25.12.7 | Done 2026-12-20, commit `1c6e7912`. Every file has the same mode and blob as the tag (10,480 files; tag object `518da412`, commit `9b2171e9`, checked against git.openwrt.org). The plan document is the only other file. |
| 3 | OpenMANET project files | Done 2026-12-20, commit `85f43813`. `LICENSE`, `docs/mt7915-mesh-er-su.md` and the 4 `scripts/tests` files are byte-identical to 1.9. The banner is hand-ported (OpenMANET's artwork, 25.12's version line). `README.md` is 1.9's, except that its software list now names 25.12.7, Linux 6.12.122, Wi-Fi drivers from 6.18.67 and Morse drivers 2.2.x. `include/version.mk` and `include/feeds.mk` are not carried (only a dormant OPKG hook). |
| 4 | mac80211 | Done 2026-12-20, commit `75fe0341`. 20 patches (21, and `PKG_RELEASE` 3, since `999-0028` in step 28, AU-3): the 14 carried and the 6 ported in 4.2, byte-identical to the series that applied with 0 failures and compiled with 0 warnings. `PKG_RELEASE` 1 to 2. |
| 5 | mt76 | Done 2026-12-20, commit `139e1112`. All 10 patches (11, 109 in the series and `PKG_RELEASE` 6 since `353` in step 28, AU-3) carried: Morse's mt7603 patches 0010–0017 (byte-identical to MorseMicro `mm/v24.10.8`) and OpenMANET's 351 and 352. 0010 is refreshed: mt76 replaced `mt7603_sta_assoc()` with `mt7603_sta_event()`, and the refreshed patch gives the same function that 1.9 built with fuzz. All 108 patches apply with no fuzz. The kmod-mt7915e install hook is kept; `PKG_RELEASE` 4 to 5. |
| 6 | hostapd | Done 2026-12-20, commit `ebbc6eb6`. All 14 patches refreshed on hostap `ca266cc2`; the 88-patch series applies with no fuzz. The result equals the research tree, apart from the planned changes: 620's wpa_supplicant half uses a new `wpas_ucode_dpp_event()` hook and `wpa_supplicant.uc` handlers; only 621's `hostapd.c` half is kept; `hostapd.uc` calls `freq_info` with 3 arguments. Fixed at port time: 900-0007's inverted 8/16 MHz check (4.2), and `CONFIG_DPP_SUPPORT` was missing from `PKG_CONFIG_DEPENDS`. `nl80211_copy.h` values match backports 6.18.67. `PKG_RELEASE` 11 to 12. Not yet built. |
| 7 | wifi-scripts | Done 2026-12-20, commit `7eb9203d`. All 5 OpenMANET file edits carried. `netifd-wireless.sh`, `wireless/mac80211.sh` and `wifi-detect.uc` apply cleanly; `mac80211.uc` and `hostapd.sh` use the hand-ports from 4.2. The changed lines equal 1.9's, apart from 25.12's own additions on the same lines (`"60G"` in `bands_order`; `beacon_prot`, `spp_amsdu` and `rsn_override` in the `hostapd.sh` variable list). M2/D-M6: wifi-scripts no longer installs the ucode `iwinfo` and `iwinfo.uc`. `PKG_RELEASE` 2 to 3. Checked: `sh -n` on the 3 shell files; 25.12's ucode compiles both `.uc` files. M9 test on a fake root with a Morse phy and an ath phy: stock v25.12.7 `mac80211.uc` writes a `5g` radio for the Morse phy; the ported file skips it and writes only the ath radio. Not yet built. |
| 8 | netifd and odhcp6c | Done 2026-12-20, commit `832bb1eb`. netifd: the 4 patches (all by Morse Micro authors) and the `init.d/network` edit carried. The patches applied to netifd `cbb83a18` with 4 fuzz-1 hunks; each lands in the right function. They are refreshed: the changed lines and diffstats are 1.9's, and the series applies with no fuzz. D-S7: one line before `case "$sendclientid"` in `dhcp.sh` and `dhcpv6.sh`. Running the real blocks under busybox ash, an unset `sendclientid` gives 1.9's client identity in every case, and explicit values behave as in stock 25.12. Build test (bcm2711): netifd `-r3` and odhcp6c `-r4` build with no compiler warnings. `PKG_RELEASE`: netifd 2 to 3, odhcp6c 3 to 4. |
| 9 | iw | Done 2026-12-20, commit `713fd4c1`. `300-event-formatting.patch` carried, byte-identical to 1.9. It applies to iw 6.17 with a 2-line offset and no fuzz. `PKG_RELEASE` 1 to 2. Build test (bcm2711): `iw-6.17-r2` builds with no compiler warnings. |
| 10 | uhttpd | Done 2026-12-20, commit `4629a09d`. Carried from 1.9: patch `0001` (`-z` custom headers), `script_timeout 300`, the commented mDNS options, and the `extra_header` and mDNS init lines. D-S6: Morse's `0018-reverse-proxy.patch` and its `reverse_proxy` to `-Y` init lines. Both patches are refreshed for `93b05e0b` and apply to a clean tree with no fuzz or offset. Corrected above: `0001` fails 1 hunk, not 2 (the getopt string; upstream added `W:`); `0018` fails 3 hunks with patch's default fuzz, not 1 (S8's count was taken with `-F3`). Review of `0018`, which is new network-facing code: two bugs fixed in `proxy.c`. `proxy_match` read past the end of URLs shorter than a prefix, and an empty replacement path (every Morse entry has one) turned `/ttyd?x=1` into the request target `?x=1`. **Accepted risk:** idle WebSocket tunnels have no timeout, and each holds one of uhttpd's 100 connections. Build test (bcm2711): compiles under `-Werror` with no warnings (no package file: owrt2512's config doesn't select uhttpd). Functional test of that binary under qemu against a test backend: path rewrites, `Content-Length` and chunked POST bodies, a WebSocket upgrade with echo, 502 with no backend, `/ttydx` not proxied, `Content-Length` plus `Transfer-Encoding` refused with 400, client `X-Forwarded-*` headers replaced, and the `-z` header on files. `PKG_RELEASE` 3 to 4. |
| 11 | Kernel generic | Done 2026-12-20, commit `e4a79706`. `pending-6.12/981-allow-external-drivers-to-enable-devcoredump.patch` carried, byte-identical to 1.9: it gives `DEV_COREDUMP` a prompt so Morse's coredump support can enable it. `hack-6.12/904-debloat_dma_buf.patch`: the same 8-line `drivers/dma-buf/heaps/Makefile` section removed as in 1.9. Stock 904 moves the heaps' `obj-` lines to a variable `heaps/` never reads, so the system and CMA heaps the Pi camera stack needs were not built. All 483 generic patches apply to linux 6.12.122 with no fuzz. Kconfig test: `DEV_COREDUMP=y` survives `olddefconfig` with 981 and is dropped without it. arm64 build of `drivers/dma-buf/`: with this 904, `system_heap.o` and `cma_heap.o` are built; with stock's heaps section, nothing is. 1.9's `DEV_COREDUMP` lines in target configs go with the bcm27xx, imx and ramips steps. |
| 12 | bcm27xx | Done 2026-12-20, commits `5d75e4be` (patches), `e163d686` (kernel configs) and `ed0383b8` (board files, images, unicam kmod). All 30 files 1.9 changed under `target/linux/bcm27xx` are carried. Patches: `991-0001`, `0003`, `0004`, `0005` and the overlay build list are byte-identical to 1.9. `991-0007` is replaced with Morse Micro's own 6.12 version (MorseMicro/rpi-linux `000a77f50668`), and `992-0001` is refreshed (one context line). All 890 bcm27xx patches apply after the generic series with no fuzz. The five Morse overlays and the Pi 3 and Pi 4 device trees compile, and in the Pi 4 B and Pi 400 device trees (the only ones 991-0005 changes, as in 1.9; corrected in step 31, KT-2) GPIO17, 23 and 24 carry the `MM_RESET`, `MM_WAKE` and `MM_BUSY` names. Configs: every line 1.9 changed is carried symbol by symbol (camera sensor menu; bcm2710 `DEV_COREDUMP` off; bcm2711 performance governor, `DEV_COREDUMP`, pstore in RAM, serdev, SPI and USB serial built in). For 6.12, `VIDEO_ST_VGXY61` is now `VIDEO_VGXY61`, the 8 PSTORE compressor symbols are gone, and 6 new sensors are pinned off. `listnewconfig` leaves only `FRAME_WARN` and the 4 symbols the camera kmods set. The rest: base-files, `cmdline.txt`, the 9 ekh01 distroconfig files and the 6 ekh01 devices are byte-identical to 1.9 or differ only by stock's own changes. The CI subtarget filter is hand-ported: with `GITHUB_ACTIONS=true` the list is bcm2710, bcm2711, bcm2712. `kmod-camera-bcm2835-unicam` uses the 6.12 legacy driver (4.4), and `CONFIG_VIDEO_BCM2835_MMAL` is dropped because no Kconfig defines it in 6.6 or 6.12. Module build: `bcm2835-unicam-legacy.ko` and `bcm2835-isp.ko` land at the kmod's paths. Metadata scan: the new device profiles and the kmod parse with no warning. Corrected above (4.4): the 18 camera overlays set `brcm,bcm2835-unicam-legacy`, not `brcm,bcm2835-unicam`. The sensor kmods and the 43430b0 firmware the new devices list come with the kmods and rpi-firmware-nonfree steps. |
| 13 | ramips | Done 2026-12-20, commit `ec7e38e8`. Of the 11 files 1.9 changed under `target/linux/ramips`, 10 are carried; the 850 GPIO PWM driver is dropped (4.4: 6.12 has `pwm-gpio` natively). `831`, `851` and the image recipes are 1.9's, and both device trees are 1.9's plus one fix (below). D-S1: halowlink2 gets `DEVICE_COMPAT_VERSION := 1.1`; the metadata test gives compat 1.1 for halowlink2 and 1.0 for HT-HD01-V2 (25.12's mt76x8 compat script changes only `tplink,re305-v1`). The board.d network and label MAC lines are carried. Configs: mt7621 `DEV_COREDUMP`, `HIGH_RES_TIMERS`, `LEDS_CLASS_MULTICOLOR`, `LEDS_PWM_MULTICOLOR`, `PWM` and `PWM_GPIO` on; mt76x8 `DEV_COREDUMP` off; `PWM_SYSFS` dropped (4.4). All 483 generic and 50 ramips patches (48 stock, `831`, `851`) apply to linux 6.12.122 with no fuzz. Every ported config value survives `olddefconfig`, and `listnewconfig` leaves only `FRAME_WARN` and, on mt7621, `PWM_MEDIATEK_RAMIPS`, which its kmod sets. mipsel build: the SD driver with 831, `leds-pwm-multicolor` with 851, `pwm-gpio` and devcoredump compile with no warnings. Fixed during the port (4.4): `#address-cells` and `#size-cells` added to `&sdhci`, so dtc no longer warns about `mm6108_sdio@0`; the compiled tree changes only by those two properties. Both device profiles parse in the metadata scan. The `kmod-hwmon-pwmfan` requests go with the boards/ step. |
| 14 | imx | Done 2026-12-20, commit `236e0405`. All 4 files 1.9 changed under `target/linux/imx` are carried. Stock 25.12 left them as in 24.10 apart from one config line (`PCI_IMX6_HOST`), so 1.9's changes apply cleanly. Carried: the `gw_venice` device (Venice-MM8108 USB, which the venice board builds) with `kmod-mm8108`, `netifd-morse` and `mm8108-firmware`; the `SYSINFO_*` and `DISTROCONFIG_EXTRA` device variables; `DEV_COREDUMP` on; GW75xx boards with eth0 as LAN. D-S2: `gw_venice` adds `gateworks,imx8mp-gw82xx-2x`, the board name of the GW82xx-2x device tree that stock patch 504 adds, and the image metadata now lists it (compat stays 1.0: imx has no compat script). A missing final newline in `cortexa53.mk` is added. Found while porting: 1.9's two extra names `gw,imx8mm-gw75xx-0x` and `gw,imx8mp-gw75xx-2x` match no device tree (the GW75xx trees use the `gateworks,` names, which stock already lists). They are harmless and carried unchanged. All 483 generic and 11 imx patches apply to linux 6.12.122 with no fuzz. Config: `DEV_COREDUMP=y` survives `olddefconfig` and is the only difference from stock; `listnewconfig` leaves only `FRAME_WARN`. The arm64 build of devcoredump has no warnings, and the metadata scan parses the profile with no warning. Venice's board config and feed patches come with the boards/ and patches/ steps. |
| 15 | Kernel module packages | Done 2026-12-20, commit `e9344221`. Carried, with the same lines as 1.9 at the same places: `kmod-leds-pwm-multicolor` after `kmod-leds-pwm`, and after `kmod-video-fwnode` the `kmod-video-cci`, `kmod-video-dw9807-vcm` and camera-sensor packages `kmod-video-imx477`, `-imx219`, `-ov5647` and `-imx708`, which the ekh01 images and the camera board config select. The video block needed placing by hand: 25.12 marks `kmod-video-fwnode` hidden and moved its neighbours (4.4). Not carried (4.4): the `kmod-i2c-mux-pinctrl` copy, since 25.12 defines that package, and `pwm.mk`, since 25.12's `kmod-gpio-pwm` ships the same `pwm-gpio.ko` and nothing selects `kmod-pwm-gpio`. imx477 and imx708 come from the bcm27xx patches, as on 24.10; every other symbol, source file and dependency is in 25.12. Test with the camera board config's kmods on bcm2711, through OpenWrt's own kmod config overlay: `listnewconfig` leaves only `FRAME_WARN`, the 7 modules resolve to `m`, and they build at the kmods' file paths with no warnings. |
| 16 | rpi-firmware-nonfree | Done 2026-12-20, commit `f33a2117`. The package's Makefile is carried byte-identical to 1.9 (4.4). It builds `brcmfmac-firmware-43430b0-sdio`, the Raspberry Pi Zero 2 W Wi-Fi firmware that the bcm2710 `rpi-3` image lists. 25.12 still ships no package with these files, and its brcmfmac driver asks for `brcmfmac43430b0-sdio.raspberrypi,model-zero-2-w` `.bin`, `.clm_blob` and `.txt` on that board: the three links the package installs to the `brcmfmac43436-sdio` files. The OpenWrt mirrors have no copy of the source, so the build fetches it from GitHub; the tarball's hash matches the Makefile's. Test build on 25.12: the package holds the three files, identical to the source, and the three links. The metadata scan lists it with no new warning. |
| 17 | OpenMANET/luci `25.12` (D-L1 to D-L3) | Done 2026-12-20, in the local LuCI repository on branch `25.12` (not pushed; the firmware pins it in step 18). Four commits, none with attribution lines. `4e5522bd` merges Morse Micro's `mm/openwrt-24.10.8` (`e54526d`) into upstream `openwrt-25.12` `4574ce50` (D-L1); `8534365e` restores upstream 25.12 behaviour the merge lost; `2dcc7709` adds `halow.loadChannelMap` (D-L2); `4b74094e` fixes `luci-bwc`. The merge commit keeps the three-way result and fixes only what would break: Morse's duplicated channel-analysis block, the `getIPv4SubnetInfo` returns and the dashboard's `frequnit`. Morse's HaLow commit is re-applied on each Morse branch from old upstream code, so where it replaced whole files, newer upstream features are missing for non-HaLow radios. The follow-up restores them for mac80211 radios, HaLow unchanged: Wi-Fi 7 (BE, EHT widths) and 6 GHz in the frequency widget, WPA3-EAP 192-bit, CCMP-256 and GCMP ciphers, Private PSK and the RADIUS request attributes, RSN preauth, LDPC, OCV, the 256-bit R0KH/R1KH help, HE/EHT widths in channel analysis, realtime diagnostics output (fixes the IPv6 traceroute timeout) and the file browser mode. Also fixed: the DFS-exclusion option never showed (its test did not match Morse's frequency value); joining a WPA-EAP network asked for a passphrase; the HaLow tab never showed the local interface; HaLow clients had no band on the dashboard; rpcd's `hostapd_cli` feature test used a broken path; `luci-bwc` could store uninitialised MCS values (a gcc 14 warning in the build test). `sae-compat` is not offered on HaLow, since netifd-morse would run plain SAE. Upstream's indoor-only channel warning reads a field 25.12's rpcd never sends; it now reads rpcd's `indoor_only` flag. D-L2: `loadChannelMap` is built on Morse's channel class with each country's default channelization. On the morse-regdb 2.15.0 data it lists the same 77 countries and picks the same channel as 1.9 for each, without 1.9's mix-up of AU's channelizations. D-L3: Morse's 24.10.8 EU/GB rules, `9dc50bf` not ported. Translations: upstream's files plus Morse's Japanese work. Morse's other `.po` changes are regenerations that revert to old upstream text (de 26 of 29, zh_Hant 1159 of 1336, ko 261 of 269 values equal upstream 23.05), so upstream's values stay. The 28 restored strings carry upstream 25.12's translations in all 47 languages, and `msgfmt -c` shows no new warnings. Kept as Morse made them on purpose: the diagnostics page, dropbear's instance switch, no second mesh RSSI threshold (Morse removed only upstream 25.12's extra copy; 1.9's two mesh RSSI options stay; corrected in step 31, LU-4), the AC/AX mode list. Build test on 25.12 (bcm2711): `luci-base`, `luci-mod-network`, `-status`, `-system`, `-dashboard`, `luci-app-ttyd`, `luci-app-filebrowser`, `luci-lib-chartjs-4` and `rpcd-mod-luci` build, and the packages contain the changes. The only remaining compiler warnings are in upstream's unchanged `csstidy`. A full JavaScript parse was blocked in this session; a structural check passed on every changed file. Evidence and the full list (F1 to F20): `openmanet-1.10-artifacts/luci/port-step17/`. |
| 18 | Feeds (`feeds.conf.default`) | Done 2026-12-20, commit `cbe5781f`. The openmanet, morse and gateworks feeds come first, in 1.9's order, so OpenMANET's packages still replace morse-feed's and Gateworks' packages of the same names, including the Morse firmware and its calibration files. openmanet follows OpenMANET/packages `1.10.0-dev` (1.9 followed `1.9.0-dev`). morse is pinned at morse-feed `main`, `c6d0267c`. gateworks is pinned at the tip of its `25.12` branch, `884f236f` (D-G1). luci is pinned at OpenMANET/luci `25.12`, `4b74094e` (step 17), which contains upstream's v25.12.7 pin `4574ce50`. packages, routing, telephony and video keep the v25.12.7 pins. The OpenWrt feeds stay on the GitHub mirrors, as in 1.9 since 1.6.0 (`77e9cc15`). Every pinned commit was fetched from its GitHub URL, and OpenWrt's `scripts/feeds` reads all 8 lines. OpenMANET/packages `1.10.0-dev` and OpenMANET/luci `25.12` aren't on GitHub yet, so a fresh `feeds update` fails for those two feeds until they're pushed, which needs your approval. The board builds here use the local copies. |
| 19 | rpcd (Morse Micro S1G patches) | Done 2026-12-20, commit `ed58d588`. 1.9 never carried Morse's rpcd patches, so the rpcd side of Morse's HaLow support was missing. The 7 Morse patches from MorseMicro/openwrt `mm/v24.10.8` (`97d4e0d7`) are carried, refreshed for rpcd `d99f703e`, with `PKG_RELEASE` 2. `iwinfo info` now reports hwmode `ah`, which Morse's `dpp-handler` and `mm_dumps.sh` test for, plus `center_width`. Scans add `s1g_operation`, and the frequency list adds band 900 and each channel's `offset`: LuCI's channel analysis and frequency widget read these. The station list reports S1G rates and uses a heap buffer, so a long list no longer overruns rpcd's 24 KiB stack buffer. Positive RSSI readings from HaLow chips are no longer wrapped. Three changes from Morse's files, each noted in its header: an unreachable hunk is left out, because the patch that sorts first returns once it has set hwmode `ah` (on Morse's tree too); the station-not-found path now releases the iwinfo backend, the leak upstream fixed for survey in `2decaec`; and a trailing space is removed. Morse's other 11 rpcd patches are upstream fixes that `d99f703e` already has. Test build on 25.12 with the Morse iwinfo: exit 0, no compiler warnings, and the package has the new fields. Found while checking the readers: Morse's rpcd sends no htmode for HaLow, so after step 17's channel-analysis fix the page would throw on the HaLow tab. LuCI `197047e8` now takes the HaLow width from `center_width` (MHz, as for the neighbouring networks), and `b47297e1` moves the firmware's luci pin to it. luci-mod-status builds with it. Also found: in Morse's iwinfo, the HaLow width and htmode calls can return an unset value; this is fixed when the iwinfo override is added to the OpenMANET feed. Evidence: `openmanet-1.10-artifacts/rpcd/port-step19/`. |
| 20 | Boards, per-board patches and `openmanet_setup.sh` | Done 2026-12-20, five commits. `4ee65dfd` carries the setup script: iwinfo is installed from the openmanet feed (D-M5), and the `-E` toolchain download now fetches `.tar.zst`, the only form 25.12.7 (and already 24.10.5) publishes; the five toolchain URLs it builds return HTTP 200. `a6d8d9e1` carries `patches/<board>/` as planned in 4.7: the videoparser, iperf3 and golang patches are dropped (25.12 has them); the two Broadcom HCI UART patches are retargeted to `kmod-hci-uart`; the Morse reset patch follows its context line to `morse-hostname.sh`; the collectd Makefile hunks are regenerated for 5.12.3; ht-hd01-v2's and venice's copies of the collectd buffer patch are replaced by the clean ekh-bcm2711 copy (the 1.9 copies had a stray `qdiff` line); and a new `0020-morse-feed-apk-valid-versions.patch` on every board gives mm-board-config and morse-regdb APK-valid versions (4.6). `0023e262` carries `boards/` with the planned changes (versions, dead kmods, `kmod-dsa-ks8995`, D-A3, D-A4, the venice ZRAM rename) and the two corrections below. `67debfd5` fixes 1.9 diffconfig lines that never took effect: kernel symbols such as `CFG80211_CERTIFICATION_ONUS` and halowlink2's PWM lines, two `PACAKGE` typos, and packages that don't exist. Each one's intent is already met elsewhere, and no resolved config changes. `fe3dd4c4` requests `gst1-mod-videoconvertscale`, the package that now holds the `videoconvert` element, for the ekh boards' repository. Checked with `openmanet_setup.sh -i -b` on all six boards and the pinned feeds: every patch applies; morse-board-config is 2.2.3 and morse-regdb 2.15.0; apart from the planned changes, the only requested symbols that resolve differently from 24.10 are `libmbedtls` (for apk-mbedtls) and docker on the MIPS boards, both expected in 4.8. Every other package difference from 24.10 is traced to a 25.12 dependency change. For example, `kmod-lib-lzo` and `kmod-crypto-acompress` go from y to m: 24.10's zram compressor option selected `kmod-lib-lzo`, which forced y, while 25.12 makes it a dependency of `kmod-zram`, which is m. The collectd tests pass on the 25.12 sources; the device-tree tests run after the bcm27xx builds. Corrections to the plan: 4.7 also needs `kmod-hci-uart` and `kmod-btusb` =y on the two ekh boards, which had both modules in their images through `kmod-bluetooth`; 4.8's pwm-fan row applies only to ht-hd01-v2, because step 13's mt7621 config gives halowlink2 the pwm feature; D-M7 belongs to the packages step (4.10 M18). |
| 21 | CI workflows | Done 2026-12-20, commit `55b8bb5d`. OpenMANET's CI is restored on top of the import as planned in 4.17. `build-firmware.yml` gets the `APK_SIGNING_KEY` secret and 4.13's key step. The five PR workflows also watch `patches/<board>/**` and `scripts/openmanet_setup.sh`, and ht-hd01-v2's and venice's also watch `boards/common/**` (D-C2). `build-release.yml`, `formal.yml` and the templates are 1.9's. The four upstream workflows skip pushes to `25.12` (D-C4). The three files 1.9 removed and 25.12's four new files are removed, and `labeler.yml` isn't restored (D-C3). Files OpenMANET never changed, such as `github-release.yml`, stay as in 25.12. `check-workflows.py` passes on the commit (13 artifact names, no duplicates), and all 19 YAML files parse. Correction to the plan: `kernel.yml` is a three-way merge, because upstream changed it too. The `proposed/` file was made from 1.9's and would have dropped 25.12's manual trigger and per-event concurrency group. A manual run works with OpenMANET's jobs, and every input they pass is declared by the shared workflows at `1c2c7d9`. The key step checks the secret against bsp-common's public key, which the packages step adds (4.12 A2); until then a release build stops at that step. Evidence: `openmanet-1.10-artifacts/r12/port-step21/`. |
| 22 | OpenMANET/packages (the packages step) | Done 2026-12-20: 25 commits on OpenMANET/packages `1.10.0-dev` (local, not pushed) and two firmware commits, none with attribution lines. Built in the 25.12.7 test tree (aarch64) as committed: `iwinfo`, the four Morse userspace packages, kmod-morse, netifd-morse, bsp-common, the camera stack, openmanetd, gpsd, the aiohttp stack and avahi. The two Morse driver kmods, mm8108-firmware, the five board packages and the theme build in the six board builds that follow. The changed board scripts have tests in their packages that fail with the old scripts; the netifd-morse scripts were tested with harnesses outside the repository (53 migration cases and 20 others). **Morse:** `3ba91e0` makes `morse_get_active_ap` static in both driver patches for kernel 6.12 (4.5); `41805af` removes mm8108-firmware's duplicate calibration files (D-M1); `1c40b40` adds the `iwinfo` override with Morse's S1G support (D-M5, M2, M4) and fixes width and htmode on an unknown channel (step 19); `b183da5` moves hostapd_s1g, wpa_supplicant_s1g, morsecli and smart-manager to mm8108-2.2.3 (D-M3); `5f7c000` updates the module parameter reference for drivers 2.2; `c77c881` gives kmod-morse the version 1.16.4. netifd-morse (`PKG_RELEASE` 8): `b82dafc` makes the first AP created the primary one, because 25.12 numbers interfaces from 01 and every AP had become secondary, which drops its RAW settings (M5); `25535a8` ships Morse's `morse.sh` and the widened channel migration (D-S4, D-S5); `dcf0377` moves `beacon_int` to the interfaces of Morse radios only (S10); `02778f5` stops two scripts from rerunning at every boot (S12). Firmware `bd1f0e78` extends patch 0020 to morse-fw (U2), and `6c702f5f` adds patch 0021 on all six boards so Morse's wireless defaults find 25.12's disabled AP (S18). **Boards:** `10e10ab` sets up the APK repository with the production public key (A1, A2, D-A2 (b)); `01dff55` runs `wifi config` again before the radio defaults (D-M7); `039d9bb` sets the restored-Wi-Fi marker on every board, before board.d (D-S3, S4); `4de3e12` drops a non-Morse radio only when it duplicates a Morse one (S11); `6dddda2` finds and enables the ekh onboarding AP (M7); `5ee7b66` moves raven's and venice's Wi-Fi defaults to a UCI default (S5, S17, S18); `98f0069` keeps restored Wi-Fi on halowlink2 and ht-hd01-v2 and enables their AP (S5, S18). **Other packages:** `496e997`, `f732135` and `58b450d` make the camera stack build on 25.12 (U7, U8); `aaf0301` pins openmanetd to a `main` commit with an APK-valid version; `e4ea62f` fixes gpsd's scons include; `b739ffe` styles the 25.12 Software page (D-A4); `0a49689` packages the aiohttp stack (4.8); `b3b67ea` restores avahi's five CVE fixes (4.18). All six setup runs pass with patches 0020 and 0021, and the openmanet feed's aiosignal 1.4.0 replaces 25.12's 1.3.1 (checked on ekh-bcm2711 and halowlink2). Corrections to the plan: 4.6 (three packages need new hashes), 4.8 item 4 (aiscot, pure-Python propcache), M7 (the AP must also be enabled), U2 (morse-fw), U8 (Morse set the same hash), D-M3 (patches refreshed), S5 (raven's channel carry-over), D-S5 (default channel, not `auto`, because mesh refuses `auto`); new S17, S18 and 4.18. On aarch64 the target Python runs the aiohttp stack under qemu-user: the C extensions of multidict, yarl and aiohttp's HTTP parser and writer load and are the ones in use, and an HTTP round trip through aiohttp's server and client works. Still to check: the same on the MIPS boards, after their builds. |
| 23 | The six board builds (sign-off) | Done 2026-12-20: **all six boards build cleanly** on openmanet-build, each from `make clean` with setup, `make download` and `make -j6`, at firmware `cadb36a1` and OpenMANET/packages `9d964fc`. ekh-bcm2711 and raven were built at `bb30c2b6`, which gives them byte-identical configs. Every image was then unpacked and checked. **Fixes the builds needed** (five firmware commits and one packages commit, local, none with attribution lines): `a6845b65` refreshes three board patches that applied at an offset; the offset left `mac80211.uc.orig` in the halowlink2 and ht-hd01-v2 images, as in their 1.8 release images. `b5f65563` makes `openmanet_setup.sh` take out and reapply a board's patches when a tree is set up again, and stop at a patch that fails instead of reporting success; its new test `scripts/tests/test_setup_board_patches.sh` (14 checks) fails 8 checks with the old script. `27cd833a` drops `ip-tiny` from halowlink2 and ht-hd01-v2: APK refuses two installed packages that both provide `ip`, and `ip-full` already gave `/sbin/ip` in 1.9. `bb30c2b6` gives halowlink2 `apk-openssl` instead of 25.12's default `apk-mbedtls`. The 6.12 kernel and the newer OpenSSL would have grown its image by four erase blocks and cut its writable flash (rootfs_data: settings, added packages and the sysupgrade config backup) from 8 blocks to 4. apk was the only program on it that used mbedtls, so leaving mbedtls out brings rootfs_data back to 8 blocks, as on 1.8.0. The margin is small: the image now ends 1.7 KB before the next block. Packages `9d964fc` turns the boards' `/etc/config/gpsd` and raven's `/etc/openmanetd/config.yml` into board defaults written at first boot, because APK refuses a board package that overwrites another package's file. They're written only while the file is still the packaged default, so edits and configs kept over a sysupgrade stay; its new test has 20 checks. `cadb36a1` corrects stale kmod-morse comments in five board configs; the resolved configs don't change. One download failed: upstream `download.pl` keeps a cached file whose hash doesn't match (ath11k-firmware here), so it never fetches the mirror copy. OpenWrt fixed this on `main` (`ffef939ec4`), not on 25.12; not carried. **Images:** ekh-bcm2711 `rpi4-mm6108-sdio`, `rpi4-mm6108-spi` and `rpi4-mm8108-usb`; ekh-bcm2710 `rpi3-mm6108-spi` and `rpi3-mm6108-sdio`; raven `raven-mm8108-usb`; venice `venice-mm8108-usb`, with all 21 board names including `gateworks,imx8mp-gw82xx-2x` (D-S2); ht-hd01-v2 23.1 MB, which leaves 155 of its 507 erase blocks for rootfs_data (175 on 1.8.1); halowlink2 32.4 MB, which leaves 8 of its 502 erase blocks, with compat version 1.1 (D-S1). **Morse:** every mm6108 image has kmod-mm6108 2.2.2 (r7), mm6108-firmware and the calibration files (ht-hd01-v2's `bcf_HD01_v2.bin` is byte-identical to 1.8.1's); every mm8108 image has kmod-mm8108 2.2.3 (r7) and mm8108-firmware 2.2.3 (r2). Every image has the 2.2.3 userspace, `netifd-morse` 8 and the `iwinfo` override, and none has kmod-morse. **Checks on every image:** the manifest matches the installed packages; the image metadata (`fwtool`, `profiles.json`) has the right board names, compat version and `25.12` / `1.10.0`; there are no `.orig` or `.rej` files. On the boards with board defaults, first boot writes them and an edit survives the next run. Every package and config difference from the 1.8.x release images (1.8.0 for halowlink2) and the 1.9 configs is explained: 25.12 changes such as `apk` for `opkg` and `luci-app-package-manager`, kmod-dot11ah now inside `morse.ko`, kmod-lib-lzo following kmod-zram's `=m`, and `ip-tiny`. GNU tar's options now appear in every config even though tar isn't selected. The only new config prompt is busybox's `FEATURE_PATH_TRAVERSAL_PROTECTION`, from a stock 25.12 patch, default off. venice's log also has 6,128 prompts from building its toolchain's kernel headers, which only shows when a toolchain is built fresh. Every log has OpenWrt's "generating empty package" warning for four or five kmods whose drivers these chips can't build; 1.9's configs request them the same way, and none is in an image. On the Raspberry Pi boards, the boot partitions' device trees and overlays are byte-identical to the kernel build and the Bluetooth UART test passes (10 checks); the ramoops test passes on the bcm2711 boards. venice's 27 device trees match the kernel's. **On the MIPS boards, under qemu-user** (row 22's open check): `hostapd_s1g`, `wpa_supplicant_s1g`, `morse_cli`, `iw`, `iwinfo` and `openmanetd` run. The aiohttp stack's C extensions load and are the ones in use, and an HTTP round trip works. The image's own `apk` (mbedtls on ht-hd01-v2, OpenSSL on halowlink2) installs from the build's signed index and refuses it without the keys. The first-boot feed scripts pass their tests with the image's busybox. |
| 24 | glib2 build determinism (found while checking the first-boot diagnostic image) | Done 2026-12-20, two commits, local, no attribution lines. Two ekh-bcm2711 builds of the same configuration (step 23 and the diagnostic build) shipped different `libglib-2.0` and `libgio-2.0`. GLib leaves its `sysprof` feature on `auto`, so meson clones the sysprof subproject from gitlab.gnome.org during the build and enables it only when libunwind is already staged, which glib2 does not declare. Step 23's build found libunwind 1.8.3 and linked sysprof-capture into libglib; the diagnostic build did not (both logs show it). 1.8.1's libglib also has sysprof. Upstream packages `master` (glib 2.88.1) still leaves it on `auto`. The collector records only when the sysprof profiler sets `SYSPROF_CONTROL_FD`, and that profiler is not packaged. Only the BlueZ tools, bluealsa, obexd, mpris-proxy and glib's own libraries link glib; nothing on the network path does. `2a163084` adds `0008-glib2-disable-implicit-sysprof.patch` on every board. `07f8e4e9` carries 0006 (libelf, same class of problem) on halowlink2, ht-hd01-v2, raven and venice too, because all six boards select libelf. Checked: glib2 host and target rebuilt with `sysprof-capture-4 skipped: feature sysprof disabled`, no git clone, and a libglib without sysprof; `openmanet_setup.sh -i -b` on all six boards applies both patches with no offset, fuzz or leftover files, and every `.config` is identical to step 23's; `test_setup_board_patches.sh` passes. The other differences between the two images are expected per-build values: LuCI's random cache token (`luci.mk` line 288), libcamera's per-build IPA signing key, and the order of the dynamic string table in four BlueZ programs (their code and data are identical). The images get rebuilt with the fix for the first-boot address problem. |
| 25 | First-boot failure: root cause, fix and six-board rebuild | Done 2026-12-20, three commits, local, no attribution lines. **Root cause:** v25.12.7 netifd's `handler_load()` (`/lib/netifd/utils.uc`) reads each wireless handler's dump with `while (!f.error())`, which never ends at end of file. With two handler scripts (`mac80211.sh` and netifd-morse's `morse.sh`) netifd never reached its event loop, so no interface came up. Upstream fixed it on `main` (`5bd4fc4c6a`), not on `openwrt-25.12`. `424ce4c1` cherry-picks it, and `b88f4b92` bumps netifd `PKG_RELEASE` 3 to 4. **A porting mistake found with it (M17):** 1.9's mac80211 handler edits were carried only into the shell scripts, which an image built with `WIFI_SCRIPTS_UCODE=y` doesn't install. `ab5bda9c` ports them to the ucode scripts (wifi-scripts `PKG_RELEASE` 3 to 4). Its message says "the same results as 1.9": true of the logic, not of DPP at run time (5.1, H-F1). **Rebuild:** all six boards at firmware `ab5bda9c` and OpenMANET/packages `9d964fc`, each from `make clean`. For every board: `.config` and kernel config identical to step 23, no patch warnings, the manifest differs only in netifd `r4` and wifi-scripts `1.0-r4`, `profiles.json` only in checksums and sizes, and no package was added or removed. Every image was unpacked and compared file by file with step 23's. Apart from the apk database, `utils.uc` and the 6 wifi-scripts files, the differences are the expected per-build values (LuCI's cache tokens; libcamera's per-build IPA key, exactly the RSA-2048 modulus in `libcamera.so`; the string-table order in four BlueZ programs) and step 24's glib fix. Boot partitions are identical (venice: ext4 files and the bootloader area). The NOR images keep their firmware metadata; ht-hd01-v2 keeps 155 free erase blocks for `rootfs_data` and halowlink2 keeps 8, but halowlink2's squashfs now ends 529 bytes before the next block boundary (1,697 at step 23). A host test runs each image's `utils.uc` on two handler scripts: it returns, and stock v25.12.7's hangs. The rpi4-mm6108-spi image was delivered (sha256 `1c7c63ec28a157b7cfbd2489e72647da656866f9f926d37dbe7bd100257137e2`). Then the port was reviewed (5.1). |
| 26 | Review fixes and six-board rebuild | Done 2026-12-21, five commits, local, no attribution lines. The review (5.1) found five more problems with a clear fix. **Firmware:** `dc2fb748` makes hostapd's two DPP ubus events return when hostapd has no ubus connection, as its radar event already does (the other events check for subscribers, which needs a connection) (H-F2; hostapd `PKG_RELEASE` 12 to 13). `9f4ec421` adds board patch 0022, which stops Morse's `50-ttyd` before its uhttpd `/ttyd` entry on boards without ttyd and exits non-zero, so the script stays for a later ttyd install (P-2; morse-bundle release +1). **OpenMANET/packages:** `1961e59` compares the survey frequency in kHz, with the frequency offset, so iwinfo reports noise again on radios that use the nl80211 backend (FW-1; iwinfo `PKG_RELEASE` 2 to 3). `7d37942` declares `wmm` in netifd-morse again (N8; `PKG_RELEASE` 8 to 9). `0e85f21` points luci-lib-morseui, luci-mod-home and the OpenMANET theme at the SVG icons luci-base 25.12 ships (L1–L3). Checked before the rebuild: 0022 in an isolated uci harness, with and without ttyd, patched and unpatched; the `morse.sh` handler dump; the iwinfo patch series refreshed and applied in order; every SVG the LuCI files now name exists in luci-base. **Rebuild:** all six boards at firmware `9f4ec421` and OpenMANET/packages `0e85f21`, each from `make clean`. For every board: `.config` and kernel config identical to step 25, no patch warnings, the same unique compiler warnings, the manifest differs only in hostapd-common and wpad r13, iwinfo and libiwinfo r3, morse-bundle, netifd-morse 9 and the three LuCI packages, `profiles.json` only in checksums and sizes, and no package was added or removed. Every image was unpacked and compared file by file with step 25's. Apart from the apk database, the differences are the changed files (`50-ttyd`, `morse.sh`, `libiwinfo`, `wpad`, `morseui.js`, the home page's `index.js`, the theme's `cascade.css`) and the expected per-build values (LuCI's cache tokens; libcamera's per-build IPA key, which lies entirely inside the key's RSA-2048 modulus). The two changed binaries were disassembled with addresses masked (aarch64, and MIPS16 on the NOR boards, whose userspace is built with `-mips16`): `wpad` changes in one function, which gains the ubus check (only `dpp_conf_failed` is compiled, because the full variant enables DPP and DPP2, not DPP3), and `libiwinfo` gains only the instructions of the kHz comparison. The other differences are addresses that moved with the code: unwind entries on aarch64; on ht-hd01-v2, 25 stored function addresses, each 4 higher, until alignment padding absorbs the 4 bytes. Boot partitions are identical (venice: the bootloader area and the ext4 files). The NOR images keep their firmware metadata. ht-hd01-v2's squashfs grew 188 bytes and keeps 155 free erase blocks for `rootfs_data`. halowlink2's grew 192 bytes and keeps 8, as on 1.8.0, but it now ends only 337 bytes before the next block boundary (529 at step 25): 338 more bytes cost it one of the 8 blocks. The handler host test passes on every image. iwinfo's two compiler warnings (`iwinfo_nl80211.c:50`, `iwinfo_cli.c:537`) come from Morse's 010 patch; 1.9's Morse iwinfo fork has the same code: no run-time effect, unchanged. The rpi4-mm6108-spi image was delivered (sha256 `3486c7086c78d10b81a985b348ff65e1599650b4f3ed9f9cb9ab78bb4d395452`). The rest of the review's findings need decisions (5.1). |
| 27 | Make 1.10 behave as 1.9, and six-board rebuild | Done 2026-12-21: 14 firmware commits, 2 OpenMANET/packages commits and 1 LuCI commit, local, no attribution lines. The user approved every change that makes 1.10 work as 1.9 does (5.1). **Firmware:** seven upstream wireless-core fixes from `main`, cherry-picked in `main`'s order with their author kept (`dc03c7f5` to `18c4f27f`; N4, N6, N7). `1b9f4ca6` applies radio config changes as 24.10's netifd did: a radio that is up with `reconf 0` (the Morse radios) or is now disabled is torn down before the new config is applied, `wifi reconf` leaves an up `reconf 0` radio alone, and a disabled radio is not set up (N1, N2). `21e6f19d` turns `dpp_configurator_connectivity` off by default, as on 1.9 (H-F1). `428cd0bf` reverts upstream's move of `config_generate` into preinit: `/etc/init.d/boot` again runs `kmodloader` and then board.d, so a USB network adapter (eth1) becomes the WAN at first boot, and `wifi config` waits while `/tmp/.config_pending` exists, as on 1.9 (F2, PR-1, PR-2, PR-5; 25.12's handling of the UCI defaults is kept). `15f589ec` leaves out a wireless option whose value doesn't parse as a number, as 24.10 did (N10). `c96d11ca` and `1be92c24` bump wifi-scripts and netifd to r5; base-files goes from 8 to 9 by its commit count. `fa732bff` pins the LuCI feed at `058425eb91`. **OpenMANET/packages:** `deef3f1` restores 1.9's `board.d/03_openmanet_wifi` on raven and venice, now limited to mac80211 radios and also enabling the default AP, which 25.12 creates disabled (venice's copy now also checks the restored-Wi-Fi marker, as raven's did on 1.9), and removes `91_openmanet_board_wifi` (PR-1). `c8b4f40` removes `90_openmanet_wifi_config`, which the 1.9 boot order makes unneeded (PR-2). **LuCI:** `058425eb91` leaves `sendclientid` unset when an interface is saved, so the DHCP client keeps its 24.10 identity (P-1). Checked before the rebuild: 16 wireless-core scenarios in a host harness (the patched core gives 24.10's result for a disabled HaLow radio at boot, disabling a running radio and enabling it again, a channel change, an AP to mesh to AP change, a radio that goes down during setup, interface indexes, and `wifi reconf` while a radio is up or being set up); the raven and venice board.d test (1.9's unchanged script fails it, because it leaves 25.12's default AP disabled); the six bsp-common tests; a parser test; the LuCI JavaScript check. **Rebuild:** all six boards at firmware `fa732bff` and OpenMANET/packages `dfb0c26`, each from `make clean`. (After the builds, the two packages commits were split again so that each holds only its own package's files; the result, `c8b4f40`, has the same tree as `dfb0c26`.) For every board: `.config` and kernel config identical to step 26, no patch warnings, the manifest differs only in base-files, bsp-common (and bsp-raven, bsp-venice), netifd, wifi-scripts and the LuCI packages, `profiles.json` only in checksums and sizes, and no package was added or removed. Every image was unpacked and compared file by file with step 26's: the differences are the changed files, the three removed scripts (`82_config_generate`, `90_`, `91_`), raven's and venice's `03_openmanet_wifi`, the apk database and the expected per-build values (LuCI's version string and cache tokens; libcamera's per-build key). A check script confirms that every changed file in every image is byte-identical to the committed source. The only new compiler warnings are two in csstidy, a host tool rebuilt because the LuCI commit changed. Boot partitions are identical (venice: the bootloader area and the 29 files of its ext4 boot partition). The NOR images keep their firmware metadata. ht-hd01-v2's squashfs grew 1,718 bytes and keeps 155 free erase blocks for `rootfs_data`. halowlink2's grew 600 bytes and crossed the 64 KiB boundary that was 337 bytes away, so it now keeps 7 blocks for `rootfs_data` instead of 8: about 256 KiB of writable space instead of 320 KiB, because JFFS2 keeps 3 blocks in reserve (SP-1 in 5.1, presented to the user). The handler host test passes on every image. The rpi4-mm6108-spi image was delivered (sha256 `e03bf5935b1c0e3bee57a7a4cee0a99094648e6ee713296aec7b3d98bd655dea`). Still open: N3 and N5 (timing; they need a device log), F1 (as on 1.8.1 and 1.9), M16 (did not work on 1.9 either) and SP-1 (halowlink2 space). |
| 28 | Plan versus done, more 1.9 behaviour restored, and six-board rebuild | Done 2026-12-21: 12 firmware commits, 3 OpenMANET/packages commits and 3 LuCI commits, local, no attribution lines. **Plan versus done.** Six reviews checked every plan item, decision and 1.9 change against 1.10 with file and line evidence. A file-by-file accounting then compared each of the 253 files OpenMANET 1.9 changes, outside the targets it doesn't build, with 1.10. Each one is carried unchanged (118), carried with all of 1.9's lines (50), ported, or dropped for a reason recorded in this plan; nothing was lost without a reason (AU-12). Every package recipe of packages `1.9.0-dev` is in `1.10.0-dev`. Both 1.9.0-dev branches had moved after 1.10 was branched; their four commits and the openmanetd commit that goes with them are carried (AU-3). **Firmware:** `7ce40079` gives halowlink2 1 MiB squashfs blocks (SP-1, chosen by the user); `75cd38d0` writes addresses and the time zone as 1.9 did (AU-1); `25e5e739` honours `wmm` again (AU-2); `aad22371` and `be8ab35c` carry 1.9's UP 6 and MT7915 traffic LED commits (AU-3); `d511888d` builds the mainline XR USB serial driver (AU-4); `584e223b` removes `.vscode/settings.json` again (AU-5); `636ebcca` pins OpenMANET/luci `a5f786453bf2` (AU-6). **Wireless scripts compared with 1.9:** 1.9's shell scripts and 1.10's ucode scripts were run on the same options and their hostapd and wpa_supplicant files compared (AP, station and mesh cases, then 545 radio option sets on six phy types, and hostapd's and wpa_supplicant's option parsers for unknown names). `d47aad9e` (AU-7), `af8b2d1a` (AU-8) and `76461956` (AU-9) restore 1.9's results. What stays different is listed in AU-10 (1.9 bugs) and AU-11 (upstream changes kept). **OpenMANET/packages:** `2d3b544` (mesh11sd defaults, BATMAN HaLow forwarding), `ff157bf` (openmanetd `0ef9c17`) and `12b96f5` (below). **LuCI:** `f8559d4fd3`, `db4fbbfa66`, `a5f786453b` (AU-6). **Patch refresh:** `55af8047` refreshes 13 of OpenMANET's S1G and Morse mac80211 patches, and OpenMANET/packages `12b96f5` refreshes python-pyrtlsdr's patch, so that they apply exactly. In the builds below, every hunk that applied with fuzz was in four of these mac80211 patches or in the pyrtlsdr patch (11 hunks on the Raspberry Pi, raven and venice builds, 5 on the two MIPS boards). Step 27's builds had the same ones: its "no patch warnings" meant no failed or rejected hunk. OpenWrt's own `scripts/patch-kernel.sh` was run over all 13 mac80211 patch folders before and after the refresh: 228 patches, no failure, the same patched source tree, and 2 inexact hunks left instead of 31. Both are offsets in the stock `ath/404-regd_no_assoc_hints.patch`, moved by OpenMANET's `903-0001`; stock patches stay unchanged. The pyrtlsdr patch gives the same file as before. **Rebuild:** all six boards at firmware `76461956`, OpenMANET/packages `ff157bf` and OpenMANET/luci `a5f786453bf2`, each from `make clean`, between 07:18 and 09:05 UTC. The two refresh commits came after the builds and leave the patched sources unchanged. For every board: `.config` and the kernel config differ from step 27 only by the XR serial module (AU-4) and the mesh11sd package name (`2d3b544`), and the kernel's vermagic changes with them; every patch message is identical to step 27's, with no failure; no compiler warning is new; the manifest differs only in the packages these commits change. Every image was unpacked and compared file by file with step 27's (halowlink2's with the `7ce40079` build): each changed file is byte-identical to the committed source, the C `iwinfo` is installed (D-M2), and `mac80211.ko` and `mt7915e.ko` have the UP 6 and traffic LED parameters. The handler host test passes on every image. ht-hd01-v2 keeps 155 free erase blocks for `rootfs_data`; halowlink2 keeps 27, and its squashfs ends 49,051 bytes before the next 64 KiB boundary (SP-1 fixed). Running the rpi4-mm6108-spi image's own `config_generate` on the host gives 1.9's first-boot settings: br-lan on `eth0` with `10.41.254.1`/`255.255.0.0`, time zone `UTC`, host name `BCM2711-0001`. On halowlink2, br-lan lists `usblan` and `lan` twice; 1.9 ships the same board files and does the same, so this is not a regression of the port. The rpi4-mm6108-spi image was delivered (sha256 `12c55d5ba69ff3a24875ad4f8099ebf3afa1b4d418a2dcdafc79e5d01f0eb3b2`). |
| 29 | 4.18's older package overrides moved to 25.12's versions, and six-board rebuild | Done 2026-12-21: 3 OpenMANET/packages commits, local, no attribution lines. You chose to update the older overrides ("Update them"). `edcc217` makes `lang/golang` identical to 25.12's (Go 1.26.12, and Go 1.27.5 for tailscale); `c93553a` moves tailscale to 1.106.4 and `6c85d16` moves gpsd to 3.26.1, each keeping OpenMANET's changes and 1.9's behaviour (4.18). node and avahi are not updated and wait for your decision (4.18). **Test build** (25.12.7 test tree, aarch64): both Go compilers, gpsd, tailscale and openmanetd build. gpsd is built with kernel PPS support, and the tailscale package has the same files as 1.9's, with the same config, init script and keep list. **Rebuild:** all six boards at firmware `7ba1c0dc` and OpenMANET/packages `9f6fa76` (now `6c85d16`, with the same files: only the golang commit's message was corrected afterwards), each from `make clean`, between 13:52 and 15:42 UTC. A first ekh-bcm2711 build stopped when the disk filled: Go's build cache, which `make clean` never clears, had reached 12 GB. It was deleted, and the build script now clears it before each board. For every board: `.config` differs from step 28 only by `gpsd-utils` (now a gpsd dependency) on the four boards with gpsd, and not at all on halowlink2 and ht-hd01-v2; the kernel config is unchanged; there is no patch warning; the only new compiler warning is gpsd's `net_ntrip.c` false positive (4.18); the manifest differs only in gpsd, gpsd-clients, gpsd-utils, libgps (ABI 30 to 31) and tailscale. Every image was unpacked and compared file by file with step 28's. The changed files are those packages' files, the Go programs rebuilt with Go 1.26.12 (openmanetd, mediamtx, openvlm, videorate), `alfred-gpsd` (now linked to `libgps.so.31`) and, as in every build, the LuCI cache tokens and the libcamera signature. In every image, tailscale's init script and config are 1.9's and `tailscaled` is built with Go 1.27.5 and 1.9's build tags, every other Go program is built with Go 1.26.12, and gpsd's init script and config are OpenMANET's, with kernel PPS support. The checks of steps 27 and 28 and the handler host test pass on every image. ht-hd01-v2 keeps 155 free erase blocks for `rootfs_data`. halowlink2 keeps 13 instead of 27, because tailscale grew (SP-2, presented to you). The rpi4-mm6108-spi image was delivered (sha256 `87cfadac2e858a7357bc184188c3f070778971c0f50fe14dbfcdc467af87111c`). |
| 30 | avahi moved to 25.12's version, and six-board rebuild | Done 2026-12-21: 1 OpenMANET/packages commit, local, no attribution lines. You chose to accept SP-2, keep node as in 1.9 and move avahi to 25.12's 0.9_rc5 ("1. a / 2. a / 3. a"). `b1ed72c` replaces the avahi recipe with 25.12's and keeps OpenMANET's `avahi-daemon.conf` and the `libavahi-compat-libdnssd` package (4.18). **Test build** (25.12.7 test tree, aarch64): every avahi package builds as 0.9_rc5-r1, both patches apply with no offset or fuzz, and switching `libavahi-compat-libdnssd` on in an already-built tree reconfigures avahi and builds `libdns_sd.so.1`. **Rebuild:** all six boards at firmware `d645e1b3` and OpenMANET/packages `b1ed72c`, each from `make clean`, between 21:07 and 22:59 UTC. The first start stopped in setup: the build tree's copy of the OpenMANET feed was at `9f6fa76`, which step 29's message fix had replaced, so it could not fast-forward; it was reset to `b1ed72c` and the run restarted. For every board: `.config`, the kernel config and `config.buildinfo` are unchanged; there is no patch warning; the manifest differs only in the six avahi packages (0.8-r9 to 0.9_rc5-r1); every new compiler warning is avahi's own (20 on every board, the same as in the test build, and on the two MIPS boards six `-Wcast-align` warnings that 0.8 also had, now at other lines). Every image was unpacked and compared file by file with step 29's. The changed files are avahi's programs, libraries and D-Bus policy, the new `avahi` user and group (`/etc/passwd`, `/etc/group`, `/etc/shadow`), apk's records and, as in every build, the LuCI cache tokens and the libcamera signature. `openmanetd` and `openvlm` differ only in their two build-ID notes; two builds of the same openmanetd source in the test tree differ in the same way. In every image, `avahi-daemon.conf` is OpenMANET's, the daemon runs as user `avahi` with a D-Bus policy for it, its socket stays `/var/run/avahi-daemon/socket`, the sonames are unchanged and only avahi's own files link them, and preinit's `80_mount_root` is unchanged. The checks of steps 27 to 29 and the handler host test pass on every image. ht-hd01-v2 keeps 155 free erase blocks for `rootfs_data` and halowlink2 13, as in step 29 (SP-2, accepted). The rpi4-mm6108-spi image was delivered (sha256 `201da4ee203d055c0082fdd378d00f07cbf7e7ace68cf2b7cb4caa0cef8598ae`). |
| 31 | Full review of the port, fixes, and six-board rebuild | Done 2026-12-22: you asked for a review of everything from the beginning, with nothing assumed. Seven review passes checked every step again, and 1.9 reference images of all six boards, built from firmware `bee61533` and OpenMANET/packages `1fd1718`, were compared with 1.10's file by file. Each finding was checked again before it was accepted; the findings and their status are in 5.2. **Fixes** (local, no attribution lines): firmware `45e646b7` (KT-1, dwc3 host-only as in 1.9), `15f9559e` (F-g, the interface's beacon interval), `c60668ad` and `2ff40b0b` (LuCI pins); OpenMANET/packages `ab04bdd` (MOR-1, iwinfo), `5a446b9` (LU-2, theme), `3e007a4` (OF-C, alfred), `e96e60f` (INT-1, INT-2, INT-6, the morse-regdb migration), `1028454` (F-g, 1.9's beacon migration) and `f754159` (a comment in the iwinfo recipe for patches 012 and 101, no rebuild needed); OpenMANET/luci `e000ddabeb` (LU-1) and `e841f7775a` (LU-5); and the plan corrections listed in 5.2. **Rebuild:** all six boards at firmware `2ff40b0b`, OpenMANET/packages `1028454` and OpenMANET/luci `e841f7775a`, each from `make clean`, between 01:18 and 04:19 UTC. For every board: `.config` and `config.buildinfo` are unchanged; there is no patch warning; the kernel config changes only by the dwc3 host-only options on the Pi boards, raven and Venice (ht-hd01-v2's kernel already had them, because it has no USB gadget support, and halowlink2 has no dwc3); the manifest differs only in alfred, iwinfo, netifd-morse, wifi-scripts, the LuCI and theme packages and, except on halowlink2, which has no dwc3, the kernel's version hash; no compiler warning is new apart from two in csstidy, a host tool that was rebuilt on ekh-bcm2711, which 1.9's build has too. Every image was unpacked and compared file by file with step 30's: the changed files are the fixes' files, apk's records and the usual build variation. A new check confirms each fix in each image; it and the checks of steps 27 to 30 and the handler host test pass on every image. ht-hd01-v2 keeps 155 free erase blocks for `rootfs_data` and halowlink2 13, as in step 30; 1.9 keeps 171 and 19 (SP-2). **Comparison with 1.9:** every difference between the 1.9 and 1.10 images of each board has a cause (5.2). Open: your decisions on OF-A, IMG-1, SC-1, F-k and F-l (5.2), and the hardware tests. |

### 5.1 Review of the port (2026-12-20)

After the first-boot failure, the user asked for a review of every change for porting mistakes. Five review passes covered the firmware at build time and at run time, LuCI, netifd-morse against 25.12's wireless core, and the OpenMANET packages at run time. Every finding below was checked against the source, the images or a host test before it was recorded.

| ID | Finding | Origin | Status |
|---|---|---|---|
| M17 | 1.9's mac80211 handler edits (S1G, DPP) were carried only into shell scripts that a ucode build doesn't install | Porting mistake (step 7, `7eb9203d`) | Fixed, `ab5bda9c` (step 25) |
| FW-1 | iwinfo reported noise 0 on every radio that uses the nl80211 backend: upstream's noise filter compares MHz with the kHz value Morse's 010 patch returns | Porting mistake (step 22, packages `1c40b40`) | Fixed, packages `1961e59` (step 26) |
| L1–L3 | LuCI icons missing: luci-base 25.12 ships only SVGs. HaLow signal icons (luci-lib-morseui), the home page's interface icons (luci-mod-home), the theme's spinner (luci-theme-openmanetargon) | Porting mistake (missed 25.12 change) | Fixed, packages `0e85f21` (step 26) |
| N8 | netifd-morse no longer declared `wmm`: 25.12's `hostapd.sh` dropped it and netifd passes a handler only declared options, so `wmm 0` on a HaLow AP was ignored | Missed 25.12 change | Fixed, packages `7d37942` (step 26) |
| H-F2 | hostapd's DPP ubus events didn't check for a ubus connection; the code is compiled for the first time on 25.12 | OpenMANET 1.8.0 code, now built | Fixed, `dc2fb748` (step 26) |
| P-2 | Morse's `50-ttyd` added a uhttpd `/ttyd` proxy entry on boards without ttyd (ht-hd01-v2, halowlink2), which 1.10's uhttpd honours | Morse script plus D-S6 | Fixed, board patch 0022, `9f4ec421` (step 26) |
| N1 | 25.12's wireless core has no `reconf`: a config change runs setup again with no teardown. netifd-morse sets `reconf=0`, so on 24.10 it was torn down first; on 25.12 `morse.sh` reloads the driver (`rmmod`, `kmodloader`, `sleep 5`) before it cleans up the old interfaces, and the teardown step that sets `mesh11sd.setup.enabled=0` doesn't run | Missed 25.12 change | Fixed in the core, `1b9f4ca6` (step 27): it reads `reconf` again, and a device that is up with `reconf=0`, or now disabled, is torn down before the new config is applied, as on 24.10 |
| N2 | 25.12 runs setup for disabled radios (upstream `4b7323e3bf`); `morse.sh` checks only interface-level `disabled`, so a disabled HaLow radio is still configured and reported up | Missed 25.12 change | Fixed in the core, `1b9f4ca6` (step 27): a disabled device is not set up, as on 24.10; `morse.sh` needs no change |
| N3 | 25.12 kills a handler run after 30 s (`DEFAULT_SCRIPT_TIMEOUT`); 24.10 had no setup timeout. Morse setup time on hardware is not measured | Missed 25.12 change | Open: timing only; needs the device's `logread` after a first boot to measure (presented to the user) |
| N4, N6, N7 | Upstream wireless-core fixes on `main` but not on `openwrt-25.12`: `830ae67b44`, `fedefbf50f`, `766052bab3` (and `5917907471`, disabled devices reported up). `fedefbf50f` needs `830ae67b44`; in `main`'s order the four apply to our `wireless-device.uc` without fuzz | Upstream | Fixed (step 27): these four, plus `105dd239ac`, `ed74b4b6ce` and `b2958254ac`, carried in `main`'s order (`dc03c7f5` to `18c4f27f`) |
| PR-1 | raven and venice: `91_openmanet_board_wifi` (S17) rewrites the Morse radio on a fresh install, so HaLow loses Morse's defaults (hostname SSID, SAE, stored or random key). The premise of S17 was false (see S17) | Porting mistake (step 22, packages `5ee7b66`) | Fixed (step 27): firmware `428cd0bf`, packages `deef3f1` |
| H-F1 | `ab5bda9c` now writes `dpp_configurator_connectivity=1` on every mac80211 AP, because 25.12's wpad has DPP2. 1.9's wpad had no DPP, so 1.9 devices never wrote it | Behaviour change (step 25) | Fixed, `21e6f19d` (step 27): off by default, as on 1.9; `morse.sh` still sets it for HaLow, as on 1.9 |
| P-1 | LuCI 25.12 gives `sendclientid` the form default `auto`, so the first save of an interface in LuCI writes it and D-S7's fallback (unset only) stops applying | Upstream LuCI | Fixed, OpenMANET/luci `058425eb91` (pinned in `fa732bff`, step 27) |
| F1 | bcm27xx board.d and preinit scripts never match the board names these images set through `distroconfig.txt` (`bcm2711,mm6108-spi` and others): the ACT LED is never set up | Pre-existing (1.8.1 and 1.9) | Unchanged: same as 1.8.1 and 1.9 (presented to the user) |
| F2 | board.d now runs in preinit, before the USB network modules load, so a USB NIC no longer becomes WAN at first boot | 25.12 change | Fixed, `428cd0bf` (step 27): 24.10's boot order restored |
| N5 | 25.12 runs one handler at a time for all radios; 24.10 serialized only devices with `serialize=1`. The 2.4/5 GHz APs come up after the HaLow setup finishes | Missed 25.12 change | Open: timing only (presented to the user with N3) |
| N10 | An integer option whose value isn't an integer (such as `txpower auto`) reached the handler as `NaN`; 24.10 left it out | Missed 25.12 change | Fixed, `15f589ec` (step 27; netifd `PKG_RELEASE` 4 to 5) |
| PR-2 | Radio numbering follows the order in which the drivers register their phys, because 25.12 runs `wifi config` from the hotplug as each phy appears; `90_openmanet_wifi_config` was a second `wifi config` writer | 25.12 change, and step 22 (packages `01dff55`) | Fixed (step 27): firmware `428cd0bf`, packages `c8b4f40` |
| PR-5 | morse-bundle's `board.d/00_system` builds the default hostname (the HaLow SSID and mesh name) in preinit, before `kmodloader`; on a Pi 3 the USB Ethernet may not exist yet | 25.12 change | Fixed, `428cd0bf` (step 27): board.d runs after `kmodloader` and the 1 s wait, as on 1.9 |
| M16 (N9) | HS2.0 on a HaLow AP: 25.12's `hostapd.sh` dropped helpers that `morse_overrides.sh` calls with `hs20=1` | Checked: it did not work on 1.9 either (`hostapd_s1g` 2.0.0 and 2.2.3 don't know `osen`) | No change (4.10, M16) |
| SP-1 | halowlink2 keeps 7 erase blocks for `rootfs_data` instead of 8: step 27's fixes add 600 bytes to the squashfs, which ended 337 bytes before a 64 KiB boundary. Writable space for the saved configuration drops from about 320 KiB to 256 KiB (JFFS2 keeps 3 blocks in reserve). 1.8.0 had 8 blocks; 1.9 keeps 19 (measured in step 31 on a 1.9 image built from `bee61533`, SP-2) | Step 27 (image growth) | Fixed in `7ce40079` (step 28): the user chose 1 MiB squashfs blocks on halowlink2, as ht-hd01-v2 already uses. halowlink2 now keeps 27 erase blocks for `rootfs_data` instead of 7 (1.8.0 had 8), and its squashfs ends 49,051 bytes before the next 64 KiB boundary. The cost is more memory per read and slower random reads |
| SP-2 | halowlink2 keeps 13 erase blocks for `rootfs_data` instead of 27: tailscale 1.106.4 (4.18) adds 910,728 bytes to the squashfs, because its MIPS binary grows from 29.8 MB to 33.4 MB before compression. Writable space for the saved configuration drops from about 1.5 MiB to 640 KiB (JFFS2 keeps 3 blocks in reserve). Released 1.8.1 keeps 14 blocks (measured on its published image, with tailscale 1.94.1 and 256 KiB squashfs blocks); 1.8.0 had 8; 1.9 keeps 19, about 1 MiB of writable space (measured in step 31 on a 1.9 image built from `bee61533` and `1fd1718`; on ht-hd01-v2, 1.9 keeps 171 and 1.10 155) | Step 29 (tailscale update) | Accepted by the user on 2026-12-21 (option (a)). After step 30 (avahi 0.9_rc5) halowlink2 still keeps 13 blocks: its squashfs grew by 304 bytes and ends 55,523 bytes before the next 64 KiB boundary |
| F3, MAC-1, L4, L5, L6 | Dormant hostapd switches; dead debug code in a mac80211 patch; theme cache-busting order; Morse's removed Chip ID field; stale rpcd ACL entries (no effect for root) | Pre-existing (1.8.1 and 1.9) | Recorded, unchanged. **Corrected in step 31 (LU-3):** L5 is a change, not pre-existing: 1.9's Status page showed the System page's Notes text as "Chip ID". 1.10 has upstream's page without that row (Morse `3326446b5b`); the Notes stay on System > General |
| AU-1 | 25.12's `config_generate` writes static addresses as a CIDR `ipaddr` list and the time zone as `GMT0` with `zonename` `UTC`. openmanetd reads `ipaddr` and `netmask` separately, so a fresh install showed `10.41.254.1/16`, and the time zone showed as GMT | Missed 25.12 change | Fixed, `75cd38d0` (step 28): written as 1.9 did |
| AU-2 | The wifi-iface `wmm` option (LuCI's "WMM Mode") had no effect on mac80211 APs: 25.12's schema lacks it and `ap.uc` always writes `wmm_enabled=1` | Missed 25.12 change | Fixed, `25e5e739` (step 28) |
| AU-3 | 1.9 work committed after 1.10 was branched: firmware `d591030` and `add47e0` (UP 6 for BATMAN mesh broadcasts) and `bee6153` (MT7915 traffic LED updates off by default); packages `1fd1718` (mesh11sd defaults, BATMAN HaLow forwarding) and openmanetd `0ef9c17` | New 1.9 commits | Carried (step 28): firmware `aad22371` and `be8ab35c`, packages `2d3b544` and `ff157bf`. The patch, test and config files are byte-identical to 1.9's |
| AU-4 | XR21 USB serial adapters had no driver: 1.9's out-of-tree `kmod-usb-serial-xr_usb_serial_common` isn't in 25.12, and step 20 only removed the request | Porting mistake (step 20, `0023e262`) | Fixed, `d511888d` (step 28): the mainline `kmod-usb-serial-xr` (`=m`). Ports are `/dev/ttyUSB*` instead of `/dev/ttyXRUSB*` |
| AU-5 | `.vscode/settings.json`, which 1.9 deletes, came back with the 25.12 import (4.1 keeps 1.9's four deletions) | Porting mistake (step 2) | Fixed, `584e223b` (step 28) |
| AU-6 | LuCI: saving a station on a USB HaLow radio turned power save on (Morse removed 1.9's USB default in APP-7672); the flash page's clock sync called the renamed `getLocaltime`; the station list lost 25.12's VLAN zone badge | Merge of Morse 24.10.8 (step 17) | Fixed, OpenMANET/luci `f8559d4fd3`, `db4fbbfa66` and `a5f786453b` (pinned in `636ebcca`, step 28) |
| AU-7 | Interworking, Hotspot 2.0, integrated RADIUS server and APuP options that 1.9's `hostapd.sh` wrote are dropped or mangled by 25.12's ucode scripts | Missed 25.12 change | Fixed, `d47aad9e` (step 28). 25.12's hostapd no longer has `osen`, the OSU options or `hs20_icon` |
| AU-8 | Running 1.9's shell scripts and 1.10's ucode scripts on the same AP and station options showed differences in client isolation, WPA-Enterprise, SAE, dynamic VLAN, IAPP, WPS, fast transition, HT40 in wpa_supplicant for stations and mesh, raw PSKs, and options outside their range (1.9 used the default; 1.10 stopped the radio) | Missed 25.12 changes | Fixed, `af8b2d1a` (step 28) |
| AU-9 | Radio settings, compared over 545 option sets on six phy types: RX-STBC and VHT-LINK-ADAPT not written, the EHT320 widths, cell density, `require_mode` applied after the rates, the HE TWT and spatial reuse checks, iw's HT40± and 160 MHz modes for adhoc and mesh, adhoc basic rates. Stock 25.12's `device_extended_features()` reported every feature as supported | Missed 25.12 changes and stock bugs | Fixed, `76461956` (step 28; wifi-scripts `PKG_RELEASE` 7) |
| AU-10 | 1.9 behaviour not carried because it never worked: `he_bss_color_disabled` and `he_spr_psr_enabled` aren't hostapd options (hostapd rejects the whole file), `mbssid` without 802.11ax fails hostapd's check, the legacy `server` option, `dynamic_ownip`, HaLow HS2.0 `osen` (M16), and the shell device option `op_class` (only the 6 GHz and S1G code ever set it, and the ucode computes both) | 1.9 bugs | Not carried (step 28) |
| AU-11 | Upstream 25.12 wireless changes kept: no `chanlist` for a fixed channel (hostapd can move after radar; on 1.9 the AP stopped), `na_mcast_to_ucast`, `reassociation_deadline` 20000, `beacon_prot`, SAE and OWE groups, `sae_pwe=2` and `rsn_overriding=0` for stations and mesh, `require_he`, the EHT beamformer options, and VHT160 with `vht160=1`. Added in step 31: `auth_algs` left to hostapd's default 3 (no WEP in either build), the adhoc interface name `phy0-adhoc0` instead of `phy0-ibss0` (nothing in OpenMANET uses the name), no per-interface `vif_txpower` (F-k), and an AP on a radio shared with a station or mesh that starts disabled until that is up (F-l) | 25.12 change | Kept (presented to the user) |
| AU-12 | Plan versus done, file by file: every file OpenMANET 1.9 changes outside the targets it doesn't build (253) was checked in 1.10, and every package recipe of packages `1.9.0-dev` (57) is in `1.10.0-dev` | Audit (step 28) | No unexplained loss. Each change is carried unchanged, ported, or dropped for a reason recorded above |

### 5.2 Full review of the port (2026-12-22)

You asked for a review of everything from the beginning, with nothing assumed. Seven review passes checked every step again against its sources: the OpenMANET feed and the device's repository setup; Morse Micro (drivers, firmware, calibration files, userspace, the images, and how netifd-morse works with 25.12's wireless core); the kernel and the three targets; the build configurations and CI; 25.12's wireless scripts against 1.9's; the rest of the system (base-files, netifd, firewall, web server, DHCP); and LuCI. Each finding below was checked again before it was accepted. For a direct comparison, 1.9 reference images were built on openmanet-build from firmware `bee61533` and packages `1fd1718` (the current `1.9.0-dev` tips), and their root filesystems were compared with the 1.10 images file by file: package lists, every changed file and its owning package, the shared libraries every program needs, and the board defaults that first boot puts in place.

| ID | Finding | Origin | Status |
|---|---|---|---|
| OF-A (BC-1) | The image tags every upstream line of `distfeeds.list` with `@openwrt` (D-A2 (b)). apk then also ignores those feeds when it looks for dependencies, so OpenMANET and Morse packages that need an upstream package can't be installed: 50 to 60 per board, for example adsbtocot, python3-pytak, Wi-Fi and Bluetooth drivers that need a firmware package, comgt and uqmi ("masked in: @openwrt"). On 1.9, opkg took dependencies from every feed. Tested with apk 3.0.5 on the ekh-bcm2711 image's database | Design mistake (step 22): D-A2 (b) was approved on a cost statement that left this out (OF-B) | Open: your decision (below) |
| OF-B | 4.12 test 6 says OpenMANET packages install normally with the feeds tagged. That holds only for packages with no upstream-only dependency | Wrong claim (4.12) | Corrected in 4.12, D-A2 and 4.8 |
| OF-C | OpenMANET's alfred 2025.5 never seeds the random generator it uses for transaction IDs. 25.12's alfred carries upstream's fix, and a timestamp printing fix | Pre-existing (1.9 has the same recipe) | Fixed, packages `3e007a4` (both upstream patches; `PKG_RELEASE` 2) |
| MOR-1 | iwinfo, and so LuCI, showed a HaLow AP's encryption as unknown. With backports 6.18 the Morse driver reports one radio, so iwinfo's multi-radio patch reads `hostapd-phyN.0.conf`; netifd-morse writes `hostapd-phyN-<ifname>.conf` | Missed change: Morse's driver takes a 6.17-only path with backports 6.18 | Fixed, packages `ab04bdd` (iwinfo `101` tries the per-interface file when the radio file is missing; `PKG_RELEASE` 4) |
| IMG-1 | With the morse-feed move to `main`, morse-board-config moves from the mm8108 2.0.0 calibration files to Morse's 2.2.3 set. 16 of 1.9's 26 BCF entries change bytes: halowlink2, and MM8108 USB units whose OTP board type is 0, 0801, 0802, 0804, 0807, 0a01 or 0a02. MM6108 boards, ht-hd01-v2 and OTP 0808 load the same bytes | Morse feed update (approved, 4.10) | Open: your decision (below). The RF effect is not measured (hardware test 14) |
| INT-1, INT-2, INT-6 | The migration for morse-regdb v2.7.0 to v2.15.0 moved every lost channel of a country to one default channel, so separate 1.9 networks became co-channel. Configs that set only a channel (what LuCI writes) got the widest width. It ran only during a sysupgrade, not for a 1.9 backup restored later | Porting mistake (step 22, packages `25535a8`) | Fixed, packages `e96e60f`: each lost channel moves to the nearest channel of the same width; a channel that still exists is only checked. Tested on 3,224 1.9 configurations: none invalid afterwards, and none of the unchanged ones touched. A boot hook migrates a restored 1.9 backup once (netifd-morse `PKG_RELEASE` 10) |
| KT-1 | Venice (i.MX8M Plus): 25.12's kmod-usb-dwc3 no longer asks for host-only, so the kernel picks its default, dual-role, wherever gadget support is on. USB1 then follows the device tree's `otg` or `peripheral` mode instead of always being a host, as on 1.9 | Missed 25.12 change | Fixed, `45e646b7` (host-only, as 24.10). The 1.9 Venice image's kernel has the same options |
| LU-1, LU-2 | LuCI 25.12 moved dialog buttons into `.button-row`. Escape no longer closed the edit, rollback, connectivity and package dialogs (Morse's selector matched only `.right`), and the OpenMANET theme no longer aligned those buttons right | Missed 25.12 change | Fixed, OpenMANET/luci `e000ddabeb` and packages `5a446b9`. The changes dialog never closed on Escape, in 1.9 either |
| LU-5 | The network pages' ACL lacked upstream's read access to `system` | Port incomplete; no effect seen | Fixed, OpenMANET/luci `e841f7775a` |
| F-g | A beacon interval set on an interface was ignored on 2.4/5 GHz radios. OpenMANET's LuCI writes it there (as in 1.9), but 25.12's scripts read only the radio's value | Missed 25.12 change: the merged LuCI and 25.12's scripts disagree | Fixed, `15f9559e` (the interface's value first, then the radio's; wifi-scripts `PKG_RELEASE` 8) and packages `1028454` (1.9's beacon migration restored; netifd-morse `PKG_RELEASE` 11). The test harness gives 1.9's values |
| SC-1 | uhttpd 25.12 lets one client address use at most 2 of the 3 script slots | 25.12 change | Kept (it stops one client starving the others). `option max_requests_per_source 3` in `/etc/config/uhttpd` restores 1.9 |
| SC-3 | firewall4's default wan zone drops forwarded packets instead of rejecting them (fresh installs only) | 25.12 change | Kept: OpenMANET's wizard sets the zone's forward policy to ACCEPT itself |
| SC-7 | base-files' version is `10~be3d18fc70`, because it counts OpenMANET's own commits; upstream's 25.12.7 index has `1722~be3d18fc70`. Only the `@openwrt` tag keeps `apk upgrade` from replacing it, and with it AU-1 and the boot order fix | Pre-existing (1.9 had the same exposure under opkg) | Added to A5's list; part of the OF-A decision |
| F-k | The per-interface `vif_txpower` option is gone on 2.4/5 GHz radios. Nothing in OpenMANET writes it, and 25.12 creates the interfaces asynchronously, so bringing it back needs an event hook | 25.12 change | Kept (recommended). Radio-wide `txpower` works |
| F-l | An AP that shares a radio with a station or mesh starts disabled until the station or mesh is up. 1.9 also stopped such an AP while its station was disconnected, so only the first seconds after boot differ. HaLow isn't affected | 25.12 change | Kept |
| KT-6 | The Pi images no longer contain the LZO modules. 1.9 had them only as a side effect of zram's compressor choice, and nothing in the image used them. 25.12's kmod-zram still pulls them in when installed | 25.12 change | No change |
| Plan text | Dated or wrong statements in this plan: OF-B, SC-4, LU-3, LU-4, MOR-5, MOR-6, MOR-11, MOR-12, IMG-2, KT-2, KT-4, BC-3, BC-4 and the counts that predate AU-3 | Plan text | Corrected in place, marked "step 31" |

**Image comparison with 1.9.** 1.9 images were built for all six boards, and each build's configuration is byte-identical to the one this review derived from 1.9's sources. On every board, every difference between the 1.9 and 1.10 images has a cause: a package version change from 25.12 (upstream sources, or Morse's feed for Morse files), a fix recorded in this plan, or a file that apk can't let two packages own. No program in either release needs a shared library that its image lacks. A few major library versions changed (libconfig 11 to 15, libgps 30 to 31, libproc2 0 to 1, libwebsockets 19 to 20, x264 164 to 165), and every program was rebuilt against them. raven's `/etc/openmanetd/config.yml` and the `/etc/config/gpsd` of the Pi boards and Venice are board defaults that first boot puts in place (step 23). Running that step on a copy of each 1.10 image gave files byte-identical to 1.9's. The SPI, SDIO and USB images differ from each other as they did on 1.9, apart from two calibration files that are now on every image. ht-hd01-v2 and halowlink2 no longer carry `ip-tiny`: apk refuses it next to `ip-full`, which provides `/sbin/ip` in both releases, and nothing in the 1.9 images used it (`27cd833a`). The calibration file change (IMG-1) is the same on the 1.9 halowlink2 image as in the sources. The kernel configurations were compared with the ones the 1.9 images carry. Apart from the dwc3 fix (KT-1), every difference comes from the 6.12 kernel or from upstream 25.12's target configurations, with no effect on the boards' functions. For example, Venice's 8250 serial driver is now a module, as in upstream's i.MX configuration, but none of Venice's serial ports uses it; and on ht-hd01-v2 and halowlink2 the kernel now ignores a real-time clock date later than 2038 at boot.

**Decisions for you.**
- **OF-A, the `@openwrt` tags (D-A2 again).** It matters once 1.10's packages are published: until the storage decision (4.14), the OpenMANET repository that `customfeeds.list` names has no 1.10 packages. Of the 50 to 60 blocked packages per board, 43 or 44 are Wi-Fi and Bluetooth drivers that need a firmware package from the `base` feed. (a) No tags, as on 1.9: every package installs, but `apk upgrade` or LuCI's Updates tab would replace packages that OpenMANET builds with upstream's whenever upstream's version is higher, for example base-files (SC-7), taking OpenMANET's fixes away. 1.9 had the same exposure under opkg. (b) Keep the tags as now: those packages install only from the shell, with every upstream dependency named as `name@openwrt`; LuCI can't install them. (c) Tag only the target and `base` lines: the Python and SDR packages install, but the drivers, comgt and uqmi still don't, and an upgrade can still replace OpenMANET's LuCI packages and batctl-full. (d) Recommended: also list OpenMANET's own copies of every feed it builds, which CI already uploads, untagged in `customfeeds.list`, and keep upstream tagged: every package installs from OpenMANET's build, and none can be replaced. (d) is set up together with the storage location.
- **IMG-1, the calibration files.** Keep Morse's matching 2.2.3 set (recommended: it is what Morse ships with the 2.2.3 firmware), or keep 1.9's 2.0.0 files, which 1.9 ran with the 2.2.3 firmware.
- **SC-1, F-k, F-l:** recommended to keep as they are.
