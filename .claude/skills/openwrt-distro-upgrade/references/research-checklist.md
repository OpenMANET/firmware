# Research checklist

Answer every question from the new release's sources before recommending or porting
anything. For each one, record the method and the evidence in the plan. The right-hand
notes say what the 24.10 to 25.12 upgrade found, as an example of the size of answer to
expect; they are not the answer for the next release.

## Contents

1. Where the fork stands
2. Carried patches
3. Kernel, wireless stack and out-of-tree drivers
4. Package manager and version strings
5. Repositories and signing on the device
6. Sysupgrade from the old release
7. Board configurations
8. Per-board patches
9. LuCI
10. Vendor feeds
11. Feed packages the fork overrides
12. CI and publishing
13. Morse Micro end to end
14. Upstream changes of behaviour
15. Questions for the owner that research raises

## 1. Where the fork stands

- Which upstream commit is the fork based on, and which branch point do the fork's
  release branches share? Has the old release branch moved since the new branch was
  cut? (In 25.12, both 1.9 branches gained commits after 1.10 was branched; they had to
  be carried later. Check again before sign-off.)
- Which files differ from that upstream commit, and for each: is it the fork's change,
  or upstream drift the fork lacks? Classify every file. This is the list the port must
  account for at the end, file by file.
- Which files does the fork delete on purpose? An import of the stock tree brings them
  back (25.12: `.vscode/settings.json`, upstream CI files).

Method: `git diff --name-status <upstream base> <fork branch>`, then compare against
later commits on the upstream stable branch to separate drift from change.

## 2. Carried patches

For every patch and file edit the fork carries (mac80211, mt76, hostapd, netifd,
wifi-scripts, iw, uhttpd, rpcd, kernel generic, each target, kernel module packages):

- Is it already in the new release? Then it may be dropped; record the upstream commit.
- Does it apply? Exactly, or with offset or fuzz? Does each hunk land in the right
  function?
- Does the code it patches still exist and still run? This is the question that
  matters most. A patch to a shell script is worthless if the new build installs a
  ucode script instead (25.12: `WIFI_SCRIPTS_UCODE=y`).
- Does it need a port to a new API (25.12: mt76 replaced a function the patch edited;
  hostapd's ucode hooks replaced C call sites)?
- Does the fork lack patches its vendor carries for the same feature? (25.12: 1.9 never
  carried Morse's rpcd patches, so part of HaLow reporting had been missing all along.)

Record one row per patch: carried byte-identical, refreshed, ported, replaced by the
vendor's version for the new base, or dropped with evidence.

## 3. Kernel, wireless stack and out-of-tree drivers

- New kernel version and wireless backports version. Do the out-of-tree drivers build
  against both? Read their kernel-version checks, then compile them.
- Kernel config symbols the fork sets: still exist, renamed, or now selected by
  something else? (25.12: `kmod-usb-dwc3` started selecting dual-role mode, changing a
  USB port's role on one board.)
- Kernel module packages the board configurations request: still exist? An out-of-tree
  module that is gone may have a mainline replacement under another name (25.12: an
  XR21 USB serial driver). Removing the request is not a port.
- Out-of-tree drivers the old release carried that mainline now has (25.12: a GPIO PWM
  driver, dropped for the kernel's own).
- Device trees: do the fork's files still compile against the new kernel's bindings?

## 4. Package manager and version strings

- Did the package manager change (25.12: opkg to apk)? What version strings does it
  accept? The check may live in the packaging tool, not in the build system's makefiles.
  Test every version string used in the fork's, the vendors' and the hardware feeds with
  the host tool built from the new release.
- How does the package manager rank the fork's build of a package against upstream's
  build of the same version? Give every package the fork changes a release number above
  upstream's, or the device cannot tell the two apart.
- Base package versions that count commits (25.12: base-files) differ between the fork
  and upstream: check what an on-device upgrade command would do with them.

## 5. Repositories and signing on the device

- Where do repository lists and keys live on the device now? What replaces the fork's
  old scripts and key packages?
- What does the upgrade command do when a listed repository does not exist or cannot be
  read? (25.12: apk refuses the whole upgrade. Never list a feed that is not published.)
- Do repository tags or pins change dependency resolution? (25.12: tagging upstream
  feeds made 50 to 60 packages per board uninstallable. Test installing a fork package
  that depends on an upstream-only package.)
- Signing: key type, how the build signs indexes, what CI needs, which secret the owner
  must load. Generate production keys on the build machine and never print them.

## 6. Sysupgrade from the old release

- Image formats and compatibility versions per board: will the old release accept the
  new image, and does any board need a compatibility bump?
- Which settings files are kept, and how are they handed over? There can be more than
  one path (25.12: `/sysupgrade.tgz` and `/tmp/sysupgrade.tar`); a migration that looks
  at only one marks settings as migrated without migrating them.
- Which stored settings mean something different on the new release (channel numbers,
  option names, defaults that used to be implicit)? Each needs a migration script and a
  test with settings saved from the old release.
- DHCP client identity, MAC address sources, interface names, radio numbering: do they
  come out the same after the upgrade? A device that changes address on upgrade is a
  support problem.
- Flash space on small boards: how many erase blocks remain for settings, and how close
  is the image to the next block boundary? Track this in every build.

## 7. Board configurations

- Resolve every selected symbol in every board's configuration against the new
  release's feeds: missing, renamed, moved to another feed, or newly pulled in.
- Expand each board's full `.config` on old and new and compare package by package.
  The interesting lines are packages a board loses without anyone having decided it.
- How are device packages installed? With one root file system per target (multi-profile
  without per-device root file systems), a package named only in the device profile is
  built but not installed. It must be `=y` in the board configuration.

## 8. Per-board patches

For each patch the setup script applies to feeds or the tree: still needed, already
upstream, or needs a refresh? Run the setup script for every board and require zero
offset, fuzz or leftover files.

## 9. LuCI

- Diff the fork's LuCI against the upstream branch it was based on to get the change
  set, then rebuild that change set on the new upstream branch. If a vendor (Morse)
  keeps its own LuCI branch for the new base, merge that and re-apply the fork's
  commits on top.
- After a merge, compare each changed file with both parents: merges drop upstream
  additions silently (25.12: an ACL entry, a renamed RPC call, a badge in a list).
- Check that the options LuCI writes are options the new release's scripts read
  (25.12: a per-interface beacon interval LuCI wrote was ignored by the new scripts).
- Icons, RPC method names and ACL files that LuCI base renamed.

## 10. Vendor feeds

For each vendor feed (Morse Micro, Gateworks): which branch or commit matches the new
release, what changed between the old pin and the new one, and which of the fork's
patches to that feed still apply. A newer vendor feed changes defaults too (25.12:
camera encoder defaults, calibration file contents, a removed USB power-save default).

## 11. Feed packages the fork overrides

List every package the fork's feed carries that the new release's feeds also carry.
For each: is the fork's version now older than upstream's? Is the override still
needed? An old override silently downgrades a package and its security fixes. Decide
each one with the owner: move to upstream's version keeping the fork's changes, or keep
with a reason.

## 12. CI and publishing

- Which workflow files does the stock import bring, and which of the fork's does it
  remove? Re-apply the fork's CI on top.
- Build host packages the new release needs (a new boot loader may need Python headers
  or modules the old boards never needed).
- Toolchain and SDK download formats and URLs the setup script constructs.
- Where packages are published: the new release must not overwrite the old release's
  packages. If storage is undecided, say so and keep it on the blocker list.

## 13. Morse Micro end to end

See `morse-micro.md`. Trace every dependency: kernel patches, mac80211 patches, driver,
chip firmware, calibration files, hostapd_s1g and wpa_supplicant_s1g, netifd-morse,
iwinfo, rpcd, LuCI, regulatory data, board packages. If a hardware vendor publishes its
own integration for the new release (Gateworks did for 25.12), read it as a reference.

## 14. Upstream changes of behaviour

Read the new release's history for the areas the fork depends on and list every change
of default, order or timing. From 25.12, the kinds to look for:

- Boot order (what runs in preinit, when modules load, when the first configuration is
  generated).
- Wireless core: how configuration changes are applied, whether radios are set up in
  parallel, setup timeouts, how unknown or non-numeric options are handled, which
  options a handler receives.
- Generated configuration formats (address notation, time zone fields) that fork
  daemons read.
- Web server, firewall and DHCP defaults.
- Options that a rewritten script no longer knows.

## 15. Questions for the owner that research raises

Give each an ID, options, evidence and a recommendation, and ask them together. From
25.12: packages a board loses; old package overrides; behaviour changes to keep or
revert; flash space trade-offs; which vendor release to move to; where to publish.
