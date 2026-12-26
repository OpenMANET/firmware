# Auditor "targets": kernel, targets, device trees, boot, images
Path list: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lists/paths-targets.tsv (447 rows). Path accounting: for EVERY line of your path list give one row: path | what it is | where it is in the other version | verdict. For a 1.9 change (file added or modified by OpenMANET or by Morse fork) the verdict is one of: CARRIED-SAME (same change present in fw110; show how you compared), CARRIED-ADAPTED (present but rewritten: compare the behaviour and say what differs), UPSTREAM-HAS-IT (25.12 already contains the change: cite file and line in up2512 or the upstream commit), DROPPED (not in 1.10 and not upstream: this is a finding unless you prove the code is not functional/not used by the six boards), NOT-USED (belongs to a target/package that none of the six boards builds: prove it from the board configs). For a 1.10 change: NEEDED-FOR (which 1.9 behaviour it preserves), NEW (not in 1.9: is it justified?), or WRONG. The owner rule is: a patch may be dropped only if upstream already includes it or it is not functional; anything Morse Micro needs must be ported.
Most rows are targets the six boards do not use (airoha, rockchip, ...): prove NOT-USED once per target from
the board configs (/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/fw19/boards, /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/fw110/boards and the resolved configs in the build outputs),
then handle them as a group. The six boards use targets bcm27xx (bcm2710, bcm2711), imx (cortexa53: venice,
raven), ramips (mt7621: halowlink2; mt76x8: heltec ht-hd01-v2). Verify that mapping yourself.
Tasks:
1. target/linux/{bcm27xx,imx,ramips,generic}, package/kernel/linux, package/firmware, package/boot,
   include/kernel*.mk, include/image*.mk: every OpenMANET/Morse change in 1.9 accounted for in 1.10.
2. Kernel configuration: compare /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/b19/out/<board>/kernel/config with /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/build31/out/<board>/kernel/config
   for all six boards (kernel 6.6 -> 6.12). Classify every option that 1.9 had =y/=m and 1.10 does not
   (and the reverse): renamed upstream / removed upstream (cite the kernel source or Kconfig) /
   REAL LOSS. Pay attention to: SPI, SDIO/MMC, USB host and gadget, GPIO, pinctrl, regulators, watchdog,
   RTC, I2C, serial, crypto used by WPA3/SAE/OWE, netfilter, bridge, batman-adv needs, tun/wireguard,
   filesystems (squashfs, f2fs, ext4, overlay, vfat), MTD/NOR, LEDs, hwmon, CAN (Gateworks), camera/video.
3. Kernel modules: compare the list of *.ko in each 1.9 image with the 1.10 image (lib/modules/*), the
   autoload files (etc/modules.d, etc/modules-boot.d) and, with the toolchain's modinfo-like tools
   (readelf/strings on .modinfo), parameters, aliases and depends of the wireless and board modules.
   Every module present in 1.9 and missing in 1.10 must be explained (built in? renamed? lost?).
4. Device trees: for every DTB and overlay in the Pi boot partitions, the Venice/Raven boot partitions
   and the two NOR uImages (extract with fdtdump.py --extract), compare 1.9 with 1.10 using dtdiff.py and
   the decompiled source. Every difference on nodes that matter to these boards (SPI, SDIO/MMC, USB,
   GPIO/pins used for the Morse chip: reset, wake, busy, interrupts; ethernet, LEDs, buttons, watchdog,
   flash partitions, regulators, UARTs, GNSS, I2C) must be explained from the DTS sources and patches.
   Compare config.txt, distroconfig.txt, cmdline.txt and other boot files line by line.
5. Image recipes and layout: partition tables and sizes, file-system types and block sizes, NOR
   partition sizes and kernel/rootfs offsets, image names, SUPPORTED_DEVICES / compat_version in the
   sysupgrade metadata (boot/fwtool-meta.json and the metadata appended to the .img.gz: see how
   unpack-disk.py handles it), DEVICE_PACKAGES. Would a 1.9 device accept the 1.10 sysupgrade image
   (read /lib/upgrade/*.sh and the platform check in BOTH root file systems)? Would the 1.10 image fit?
6. Boot firmware: rpi-firmware blobs/versions, u-boot or boot scripts for Venice/Raven, kernel command
   lines, console settings, initramfs/preinit differences in the target base-files (board.d, 02_network,
   diag.sh, platform.sh), LED/button definitions.
