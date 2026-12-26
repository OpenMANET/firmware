# Auditor "morse-kernel": Morse Micro kernel side (HIGHEST PRIORITY AREA)
Path list: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lists/paths-morse-kernel.tsv (59 rows: package/kernel/mac80211 in the firmware tree). Path accounting: for EVERY line of your path list give one row: path | what it is | where it is in the other version | verdict. For a 1.9 change (file added or modified by OpenMANET or by Morse fork) the verdict is one of: CARRIED-SAME (same change present in fw110; show how you compared), CARRIED-ADAPTED (present but rewritten: compare the behaviour and say what differs), UPSTREAM-HAS-IT (25.12 already contains the change: cite file and line in up2512 or the upstream commit), DROPPED (not in 1.10 and not upstream: this is a finding unless you prove the code is not functional/not used by the six boards), NOT-USED (belongs to a target/package that none of the six boards builds: prove it from the board configs). For a 1.10 change: NEEDED-FOR (which 1.9 behaviour it preserves), NEW (not in 1.9: is it justified?), or WRONG. The owner rule is: a patch may be dropped only if upstream already includes it or it is not functional; anything Morse Micro needs must be ported.
Also yours: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/pk19 vs pk110: drivers/ (morse_driver, wifi), morse-micro/{mm6108-driver, mm6108-firmware,
mm8108-driver, mm8108-firmware, morse-copy-coredump, tests}; and the Morse feed (morse19 vs morse110 and
morse110-asbuilt) parts that provide kernel modules, firmware, board config files (BCF), regdb.
Tasks:
1. Which packages provide the Morse driver, firmware and BCF files in each of the nine images, on each
   side? Prove from manifests + package databases in the images + build.log (not from Makefile reading alone).
   Record driver version, firmware version/file names + sha256, BCF file names + sha256, on both sides,
   per image. Every file under /lib/firmware (morse and others) compared 1.9 vs 1.10.
2. mac80211/cfg80211 (backports): versions on both sides (1.9: which backports version; 1.10: which).
   Full patch series of package/kernel/mac80211 in fw19 and fw110 vs upstream (up2410, up2512). For every
   OpenMANET/Morse patch in 1.9 (S1G support, mesh, rate control, anything): where is each hunk in 1.10?
   Unpack the backports tarball of each side into your work folder, apply the series in order exactly
   as the build does (see build.log "Applying" lines for the order and the patch dirs) and confirm it
   applies cleanly; then compare the Morse-related functions in the two patched trees (S1G channel
   handling, cfg80211 S1G reg rules, nl80211 attributes, mesh S1G, AID/TIM, rate control hooks,
   ieee80211_s1g_* helpers, 4-address/WDS, anything the Morse driver calls). Report semantic differences.
3. Morse driver source (unpack the driver tarballs/sources used by each side; see package Makefiles for
   PKG_SOURCE and patches): diff 1.9's driver vs 1.10's driver. Version change? Which compat #if paths
   (KERNEL_VERSION / backport checks) are taken with kernel 6.12 + the 1.10 backports vs kernel 6.6 + the
   1.9 backports? Every cfg80211/mac80211 symbol the 1.10 driver module imports (readelf on morse.ko from
   the image, undefined symbols) must be exported by the modules in the same image (check with the
   toolchain's nm/readelf on mac80211.ko, cfg80211.ko, compat.ko and the kernel's exported symbol list in
   the build output). Check vermagic and modversions consistency.
4. Module parameters and load configuration: /etc/modules.d/*morse*, /etc/modprobe.d, any script that
   passes parameters (country, bcf, spi/sdio settings, enable_* flags, thin_lmac, virtual_sta_max ...),
   in every image, 1.9 vs 1.10. Parameter names in the .modinfo of the 1.10 module must include every
   parameter that scripts in the 1.10 image pass (an unknown parameter makes modprobe fail).
5. Bus paths per image: SPI (rpi3/rpi4 spi images, heltec), SDIO (rpi sdio images, halowlink2?), USB
   (rpi4-mm8108-usb, raven, venice): prove from DTS/overlays/kernel config/driver id tables which bus each
   board uses and that the driver's bus glue, the kernel options (SPI controller driver, MMC host, USB
   host), the device-tree compatible strings and GPIOs (reset, wake, busy/irq, power) match on both sides.
6. Firmware loading: names the driver requests (strings in morse.ko / source) vs files in the image;
   BCF selection logic (board type from OTP / uci / module param) in both versions; coredump helper.
7. Regulatory: Morse regdb (morse-regdb package / S1G channel tables in driver and hostapd_s1g): per
   country channel lists and duty-cycle/power rules, 1.9 vs 1.10. (Owner decision: keep Morse's newer
   EU/GB rules. Report every country whose rules differ, with the differences.)
8. The pk110 morse-micro/tests and drivers tests: run what can run on the host; say whether each can fail.
