# Auditor "images": static functional analysis of the nine image pairs (what is really on the device)
Inputs: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/img/19/<image>/root and /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/img/110-build31/<image>/root (+ boot). Work mechanically and
completely: write scripts that process all nine pairs and keep their outputs.
Tasks:
1. File inventory diff per image pair (path, type, mode, size; for scripts/configs a content hash).
   Group: only-in-1.9, only-in-1.10, changed. Explain every only-in-1.9 file that is not a kernel module
   or opkg metadata: which package owned it in 1.9 (usr/lib/opkg/info/*.list), and what happened in
   1.10 (package gone? file moved? renamed?). Unexplained = finding.
2. Package DB diff: 1.9 opkg status (usr/lib/opkg/status) vs 1.10 apk DB (lib/apk/db/installed): name
   mapping, missing packages, version regressions.
3. Executables: for every ELF in the 1.10 images: architecture matches the board; every NEEDED
   library resolves inside the image; interpreter exists. For every script (#!): interpreter exists.
4. Missing commands: for every shell script in the 1.10 images (init.d, uci-defaults, hotplug.d, /lib,
   /usr/libexec, /usr/bin, /usr/sbin, /sbin, /etc/*, rpcd plugins) extract invoked external commands
   (best effort parser + manual review of the unknowns) and check they exist in the image (file in
   PATH or busybox applet: get the applet list from the busybox symlinks AND the binary). Do the same
   on the 1.9 images to separate PRE-EXISTING from new. Also grep all scripts for: opkg, /usr/lib/opkg,
   /etc/opkg, lua, swconfig, iptables/ip6tables/ebtables, ifconfig/route/brctl/iwconfig, wget/curl/
   uclient-fetch, nc, awk/sed/grep options that busybox may lack, jsonfilter, jq, python3 modules.
5. ucode: every *.uc and ucode script in the 1.10 images: required modules (require/import of fs, uci,
   ubus, nl80211, rtnl, uloop, struct, math, socket, digest, log ...) exist as /usr/lib/ucode/*.so or
   /usr/share/ucode/*; syntax-check each with the host ucode (-c or compile-only mode if it has one;
   find out from its --help) without executing image code.
6. Python: packages installed vs 1.9; for each OpenMANET python program, imported modules are present
   for the image's python version (and compiled extension modules match the python ABI tag).
7. Services: /etc/init.d and /etc/rc.d links (enabled set, START/STOP order) 1.9 vs 1.10; for each
   OpenMANET/Morse service the procd command line refers to existing binaries/configs.
8. Kernel side per image: modules in lib/modules/<ver> (1.9 vs 1.10), modules.d autoload lists refer to
   existing .ko, every .ko's vermagic equals the kernel version of the image, module dependency
   ("depends=" in .modinfo) all present.
9. /etc: config files, uci-defaults, crontabs, sysctl, passwd/group/shadow structure (NOT hashes),
   hotplug.d, /etc/board.d, banner, keys present (paths only).
10. Sizes: root file system and image sizes vs the device limits (NOR boards: partition sizes are in the
    DTS/fwtool metadata; SD boards: partition sizes), free space.
Report per image AND a cross-image summary; state plainly which findings are the same on all images.
