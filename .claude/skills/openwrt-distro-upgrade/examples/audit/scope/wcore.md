# Auditor "wcore": OpenWrt's own wireless stack (non-S1G parts and the glue that S1G depends on)
Path list: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/lists/paths-wcore.tsv (108 rows). Path accounting: for EVERY line of your path list give one row: path | what it is | where it is in the other version | verdict. For a 1.9 change (file added or modified by OpenMANET or by Morse fork) the verdict is one of: CARRIED-SAME (same change present in fw110; show how you compared), CARRIED-ADAPTED (present but rewritten: compare the behaviour and say what differs), UPSTREAM-HAS-IT (25.12 already contains the change: cite file and line in up2512 or the upstream commit), DROPPED (not in 1.10 and not upstream: this is a finding unless you prove the code is not functional/not used by the six boards), NOT-USED (belongs to a target/package that none of the six boards builds: prove it from the board configs). For a 1.10 change: NEEDED-FOR (which 1.9 behaviour it preserves), NEW (not in 1.9: is it justified?), or WRONG. The owner rule is: a patch may be dropped only if upstream already includes it or it is not functional; anything Morse Micro needs must be ported.
Packages: package/kernel/mt76, package/network/services/hostapd (the firmware tree's hostapd, used for
2.4/5 GHz and as base of the ucode glue), package/network/config/netifd, package/network/config/wifi-scripts,
package/network/utils/iw, iwinfo (in 1.9: package/network/utils/iwinfo in the firmware tree; in 1.10 it is
/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/pk110/utils/iwinfo in the OpenMANET packages feed: verify which iwinfo ends up in each image and how).
Tasks:
1. Patch accounting as above, for every patch/file. For hostapd: list the full patch series of both
   versions (fw19 vs fw110, and what upstream has), and for each OpenMANET/Morse patch in 1.9 state where
   its hunks are in 1.10. If a patch was "refreshed" or "ported", diff the old and new patch hunk by
   hunk and report every hunk that changed meaning or disappeared.
2. Wireless configuration pipeline. 24.10 used shell scripts (/lib/netifd/wireless/mac80211.sh,
   /lib/netifd/hostapd.sh, /lib/wifi/mac80211.sh ...) and 25.12 uses ucode (wifi-scripts: /lib/netifd/
   wireless/*.uc or /usr/share/ucode/wifi/*, schema json files). Using the two image root file systems:
   list every UCI option of wifi-device and wifi-iface that the 1.9 scripts read, and check that the
   1.10 scripts read it and produce the same hostapd/wpa_supplicant setting. Report every option that
   1.9 honoured and 1.10 ignores, rejects or treats differently (defaults included). Do the same for
   options that OpenMANET's own packages write into /etc/config/wireless (grep the images for
   "uci set wireless", uci-defaults, board scripts, LuCI JS under /www).
3. Run the 1.10 ucode wifi scripts on the host where that is possible (ucode binary is given in the
   brief; write stubs for ubus/iw calls as needed) with wireless configs that are typical for these boards
   (AP, STA, 802.11s mesh, WDS/4addr; WPA2, WPA3-SAE, OWE, none) and compare the generated
   hostapd.conf / wpa_supplicant.conf with what the 1.9 shell scripts generate for the same UCI input
   (run the 1.9 shell functions on the host with stubs too). Say clearly what was run and what was only read.
4. mt76 (USB/PCIe 2.4/5 GHz radios used next to HaLow): driver set, firmware files, patches, module
   options in both images.
5. iw and iwinfo: commands and output fields that scripts in the images parse (grep the images for
   "iw " and "iwinfo" callers) still exist with the same format; S1G/HaLow patches in iw/iwinfo present.
6. hostapd/wpa_supplicant builds of the FIRMWARE tree package: which variant is in each image (wpad-*,
   hostapd-*), compile-time options (.config of the package in build.log), ubus/ucode interfaces
   (/usr/share/hostap/*.uc) that other scripts call.
