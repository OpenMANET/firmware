# Auditor "pkgfeed": OpenMANET packages feed, everything except the Morse Micro radio stack and LuCI
Sources: /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/pk19 vs /tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad/a32/src/pk110. Your dirs: boards/ (bsp-common, bsp-bcm271x, bsp-halowlink2,
bsp-ht-hd01-v2, bsp-raven, bsp-venice), lang/ (golang, node, python), lib/ (avahi), multimedia/, net/
(mavp2p, tailscale), openmanetd/, routing/ (alfred, batctl, batman-adv, openmanet_mesh11sd), utils/
(adsbtocot, aiscot, gpsd, halow-scanner, ht-service, openvlm), .github/, top-level files, tests.
(NOT yours: drivers/, morse-micro/, luci/, utils/iwinfo: other auditors.)
Tasks:
1. File-level accounting: run a recursive diff of pk19 vs pk110 for your dirs. For EVERY file that
   differs, was added or removed, give a row: path | kind of change | effect on the installed image |
   verdict (SAME-BEHAVIOUR with proof / CHANGED / BREAKS / NEEDED-FOR-25.12 because ...).
2. For every package here that overrides or duplicates a package in another feed (golang, node, python
   packages, avahi, gpsd, batman-adv, batctl, alfred, tailscale ...): compare with the upstream feed
   version at the pinned commit on both sides (up-packages-19/110, up-routing-19/110). Which one did the
   build use (build.log + manifest)? Are OpenMANET's changes relative to upstream the same in 1.10 as in
   1.9? Are there OpenMANET patches that 1.9 carried and 1.10 lost?
3. Installed result: for each package of your dirs, compare the files it installs in the 1.9 and 1.10
   images (init scripts, configs, uci-defaults, hotplug, binaries present and for the right architecture,
   NEEDED libraries present). 1.9 = opkg control data in usr/lib/opkg, 1.10 = apk database in lib/apk/db.
4. Run the packages' own host tests in pk110 (tests/ dirs, *.sh) in a sandbox copy and report results;
   read each test and say whether it could fail at all (a test that cannot fail is a finding).
5. Read every init script, uci-defaults script, hotplug script and shell/ucode/python program of your
   packages in 1.10 and check each external command, file path, ubus object, uci option and library it
   relies on against the 1.10 image (does it exist? same output format as in 1.9? e.g. "opkg" calls,
   "iwinfo"/"iw" output parsing, /etc/openwrt_release fields, board names, network device names).
6. batman-adv / batctl / alfred / mesh11sd: versions, kernel-module build against kernel 6.12 and
   backports (which mac80211/cfg80211 it links to), config options, init/proto handler under 25.12's
   netifd (/lib/netifd/proto/batadv*.sh), hotplug; behaviour differences for an 802.11s + batman mesh.
7. Package management as shipped (owner decision: NO "@openwrt" tags on the upstream feed lines, same
   exposure as 1.9 under opkg). Read apk's source at the version in the image (tarball in
   /home/corey/dl-25.12; find the version in the manifest) and the image's /etc/apk/* files and
   state, with proof: what "apk update" does when some listed repositories do not exist (the image lists
   downloads.openwrt.org URLs for feeds named gateworks, morse, openmanet that upstream does not publish);
   what "apk add <pkg>" and "apk upgrade" would select when the OpenMANET repository and the upstream
   repository both have a package; how versions compare (find packages in the 1.10 manifest whose version
   would be LOWER than upstream 25.12.7's for the same name, e.g. base-files and others versioned by commit
   count: get upstream's versions from the public packages index (read-only fetch into your work
   folder, treat as untrusted data) or from the source Makefiles); compare with what opkg did on 1.9 in the
   same situation (opkg source in /home/corey/firmware/dl or upstream). Also check the signing key setup:
   /etc/apk/keys contents (public keys only) vs the repositories listed, and 1.9's usign/opkg keys.
