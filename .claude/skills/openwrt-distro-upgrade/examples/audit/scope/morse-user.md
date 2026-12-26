# Auditor "morse-user": Morse Micro user space and HaLow configuration (HIGHEST PRIORITY AREA)
Sources: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/pk19 vs pk110: morse-micro/{hostapd_s1g, wpa_supplicant_s1g, netifd-morse, morse_cli,
morsecli, openmanet-morse-stack, smart-manager}, utils/iwinfo (1.10) + fw19 package/network/utils/iwinfo
(1.9), routing/openmanet_mesh11sd (mesh side, together with auditor pkgfeed), utils/halow-scanner; the
Morse feed (morse19 vs morse110/morse110-asbuilt): every package that ends up in an image except pure
kernel/firmware ones; and in the firmware tree: package/system/rpcd and package/network/config/* changes
that exist for S1G/HaLow.
Tasks:
1. Inventory: for each of the nine images, which Morse-related user-space packages are installed on each
   side (from the package DB in the image + manifest), versions, and every installed file. Report each
   file present in 1.9 and absent in 1.10 (and reverse) with its role.
2. hostapd_s1g / wpa_supplicant_s1g: source versions on both sides (Morse hostap fork tags/commits),
   patch series, build .config (from build.log), features compiled in (SAE, OWE, mesh, WPS, DPP, 11ah
   options, ubus/ucode support). Unpack and patch both in your work folder; confirm patches apply; diff
   the OpenMANET patches old vs new hunk by hunk. Binaries and their NEEDED libs in each image.
3. The HaLow wireless handler. In 1.9 (24.10 netifd, shell): /lib/netifd/wireless/morse.sh and helpers
   (/lib/netifd/morse/*, hostapd_s1g glue). In 1.10 (25.12 ucode netifd/wifi-scripts): whatever
   netifd-morse installs. This is the centre of the port. Do all of:
   a. List every UCI option (wifi-device type morse and its wifi-ifaces) that the 1.9 handler reads, with
      its default, and what it produces (hostapd_s1g.conf / wpa_supplicant_s1g.conf line, morse_cli command,
      iw command, module parameter, sysfs write). Do the same for 1.10. Report every option that is read
      in 1.9 and not in 1.10, default changes, and output differences.
   b. Run BOTH handlers on the host with stubs (uci via the host uci with its own -c and -t dirs, jshn,
      ucode from the build tree; stub out iw, morse_cli, ubus, hostapd binaries so they record their
      arguments) for a matrix of configs: modes ap, sta, mesh (802.11s), adhoc if supported, ap+mesh,
      wds; encryption none, sae, owe, psk2 if supported; several countries (US, EU, AU, JP, GB), channels
      and bandwidths (1/2/4/8 MHz); with the default config that each board's uci-defaults generate.
      Compare generated config files and recorded commands line by line. Include negative controls
      (prove that your harness detects a difference when you inject one).
   c. Check the handler's interaction with netifd in 25.12: how netifd finds and calls the handler
      (read netifd's source/ucode in the image: wireless.uc, /lib/netifd/wireless/*, /usr/share/ucode,
      schema json), required script interface (dump/setup/teardown, json-schema validation of options:
      would any HaLow option be REJECTED or dropped by 25.12's schema validation?), process supervision
      (how hostapd_s1g/wpa_supplicant_s1g are started, restarted, reloaded), ubus objects.
   d. Wireless detection on first boot: how /etc/config/wireless gets its HaLow radio section in 1.9
      (/lib/wifi/*.sh + "wifi config") vs 1.10 (/etc/board.d, wifi-scripts' "wifi config" / detect ucode);
      prove the morse radio section is created with the same options/defaults for every image.
4. morse_cli / morsecli: versions, commands used by scripts in the images (grep all callers in both
   images incl. LuCI rpcd backends, smart-manager, openmanetd, halow-scanner, mesh scripts) and whether
   each command and its output format still exists in the 1.10 binary/source.
5. uci-defaults, hotplug, init scripts of the Morse packages and of openmanet-morse-stack: read each,
   1.9 vs 1.10; first-boot result for wireless/network/mesh; regulatory domain / country handling
   and any migration of old values on upgrade.
6. iwinfo with S1G: source + patches on both sides; fields LuCI and scripts consume (frequency in kHz/MHz,
   channel, bandwidth, hwmode strings, scan results, assoclist) for a morse radio: same on both sides?
   rpcd iwinfo plugin and any S1G changes in rpcd: same ubus API?
7. Mesh: 802.11s over HaLow parameters (mesh_id, mesh_fwding, mesh params via iw/hostapd/wpa_supplicant_s1g),
   mesh11sd integration, batman-adv over the HaLow interface (MTU, 4addr), DCS/channel switch, smart-manager.
