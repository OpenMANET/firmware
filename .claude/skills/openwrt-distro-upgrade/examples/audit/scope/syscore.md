# Auditor "syscore": base system
Path list: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lists/paths-syscore.tsv (31 rows). Path accounting: for EVERY line of your path list give one row: path | what it is | where it is in the other version | verdict. For a 1.9 change (file added or modified by OpenMANET or by Morse fork) the verdict is one of: CARRIED-SAME (same change present in fw110; show how you compared), CARRIED-ADAPTED (present but rewritten: compare the behaviour and say what differs), UPSTREAM-HAS-IT (25.12 already contains the change: cite file and line in up2512 or the upstream commit), DROPPED (not in 1.10 and not upstream: this is a finding unless you prove the code is not functional/not used by the six boards), NOT-USED (belongs to a target/package that none of the six boards builds: prove it from the board configs). For a 1.10 change: NEEDED-FOR (which 1.9 behaviour it preserves), NEW (not in 1.9: is it justified?), or WRONG. The owner rule is: a patch may be dropped only if upstream already includes it or it is not functional; anything Morse Micro needs must be ported.
Tasks:
1. Account for every row (base-files, uhttpd, rpcd, odhcp6c, include/version.mk, include/feeds.mk, rules.mk,
   version, version.date, LICENSE ...).
2. Version identity: compare /etc/openwrt_release, /etc/os-release, /etc/openwrt_version, /usr/lib/os-release,
   banner, /etc/board.json generation (board.d) and "ubus call system board" inputs in the 1.9 and 1.10
   images. Which programs in the images parse these values (grep) and do they still get what they expect?
3. Base system differences 24.10 -> 25.12 that change behaviour for THESE images. Work from the two root
   file systems, not from release notes: for each of the following compare the installed files, init
   scripts, default configs and (where behaviour changed) the source: busybox (applet list from the
   binary's strings/symlinks, and its config in build.log), procd/init (inittab, preinit, rc.d order:
   list every /etc/rc.d link in both, with START numbers), ubus/rpcd (ACL files, plugins), netifd
   (protocol handlers present, /lib/netifd/*), firewall4/nftables, dnsmasq/odhcpd/odhcp6c defaults
   (/etc/config/dhcp, network, firewall, system defaults and the uci-defaults that create them),
   dropbear, uhttpd (+ TLS library, certificates, ports), logd, urandom-seed, ntp, hotplug.d, fstools/
   block-mount, mtd/ubi tools, opkg -> apk (files, lists, keys, what "installed packages" tools read).
4. Scripts calling missing things: for every shell/ucode/lua/python script in the 1.10 images that is
   NOT byte-identical to upstream 25.12's file, check that each external command it calls exists in that
   image (PATH search incl. busybox applets) and that sourced files (/lib/functions/*.sh, /usr/share/libubox/jshn.sh ...)
   exist. Report callers of opkg, lua (is lua still installed where 1.9 needed it?), swconfig, iptables,
   and any other tool that 25.12 no longer ships. (The auditor "images" does a broad version of this; you
   concentrate on base-system scripts and on reading the callers' logic.)
5. uci-defaults: list every file in /etc/uci-defaults of each 1.10 image and its 1.9 counterpart; read
   each one that differs or is new/missing; state the effect on first boot. Check ordering dependencies.
6. Default configuration result: for each image pair compare /etc/config/* as shipped; for config that
   is generated on first boot (network, wireless, system) compare the generator scripts' inputs/outputs.
