# Auditor "upgrade": in-place upgrade from OpenMANET 1.9 to 1.10 (sysupgrade keeping settings) and first boot
The owners' devices run 1.9. They will flash the 1.10 sysupgrade image, normally keeping settings.
Inputs: both image sets (root file systems), sources.
Tasks:
1. Acceptance: the 1.9 system runs ITS OWN /sbin/sysupgrade, /lib/upgrade/*.sh, platform_check_image and
   fwtool/metadata check against the NEW image. For each of the nine images: read the 1.9 code path and
   the 1.10 image's metadata (appended metadata of the .img.gz: see /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/tools/unpack-disk.py; NOR:
   boot/fwtool-meta.json; the images are in /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/build31/out/<board>/bin and /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/b19/out/<board>/bin) and
   prove whether the 1.9 device accepts it (board name from /tmp/sysinfo/board_name as generated on 1.9
   vs supported_devices of the 1.10 image; compat_version; image format checks; partition table checks
   and "partition layout changed" handling for the SD images; size check on NOR).
2. What is kept: the 1.9 system decides what to save (its /sbin/sysupgrade list_conffiles, /etc/sysupgrade.conf,
   /lib/upgrade/keep.d/*, opkg conffiles lists). Build the exact list of paths a default 1.9 device keeps
   (from the 1.9 image's files). Then for each kept file: how does 1.10 read it?
   a. /etc/config/*: for every config file kept, check that the 1.10 consumers accept the 1.9 content:
      network (device/bridge syntax, batman proto options), wireless (HaLow radio section written by 1.9:
      type, path, band/htmode/channel options, country; wifi-iface options) -> does the 1.10 handler
      configure the same radio the same way? Is the radio's "path" still matched in 1.10 (compare how
      1.9 and 1.10 derive the path for SPI, SDIO and USB radios under kernel 6.6 vs 6.12: sysfs paths can
      change between kernels: derive from DTS/driver names)? dhcp, firewall, system, uhttpd, dropbear,
      luci, rpcd, ucitrack, openmanet*, mesh11sd, alfred, batman-adv, gpsd, tailscale, any OpenMANET
      config. Report options that 1.10 no longer understands, renamed sections, changed defaults that a
      kept file would mask or un-mask.
   b. /etc/passwd, group, shadow: users/groups that 1.10 services need but a kept 1.9 file lacks (how
      does 25.12 add them: apk scripts at build time vs first boot?).
   c. keys/certs (paths only), crontabs, rc.local, opkg configs carried over (harmless?), /etc/uci-defaults
      never kept? /etc/board.json regenerated?
3. Migration scripts: which uci-defaults in the 1.10 images run after an upgrade (all of them: they are in
   the new rootfs) and what each does to KEPT configs (idempotent? would any overwrite user settings
   that 1.9 kept, or fail to migrate a 1.9 value: regdomain/country names, channel numbering, bandwidth
   option names, package feed files, theme, hostname, network layout)? Compare with what the same
   scripts did in 1.9.
4. Things that must NOT survive: 1.9 files in the keep list that would break 1.10 (old init scripts in
   /etc/init.d are not kept, but check /etc/hotplug.d, /etc/rc.local, /lib/... entries in keep.d lists,
   /etc/opkg, old LuCI cache/config, /etc/modules.d kept?).
5. The reverse direction for information: would a 1.10 device accept a 1.9 image (downgrade)?
6. Fresh install first boot (no kept settings): order of preinit -> board.d -> uci-defaults -> config
   generation -> services for a typical image, compare the resulting default network/wireless/system
   config with 1.9's result as far as it can be derived by running the generator scripts on the host
   with stubs (state exactly what was run).
7. Package feeds after upgrade: /etc/apk/repositories.d/* in the image vs kept 1.9 files (/etc/opkg/*);
   is customfeeds.list kept and what does it contain after the 1.10 uci-defaults run?
