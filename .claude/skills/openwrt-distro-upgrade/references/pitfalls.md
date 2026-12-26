# Pitfalls: what the 25.12 upgrade got wrong, and how each was found

Every entry is a real defect or surprise from the 24.10 to 25.12 upgrade. The next
release will break different lines, but the same kinds of places. Use this as a list of
where to look, not as a list of things to fix.

Classes used when recording a finding:
**porting mistake** (the port did it wrong), **missed upstream change** (upstream changed
something the fork depended on), **pre-existing** (the old release had it too),
**accepted** (the owner chose to keep the new behaviour).

## Contents

1. Edits that landed where nothing runs them
2. Requests removed instead of ported
3. Upstream changed a default, an order or a limit
4. Scripts rewritten upstream: options lost or changed
5. Units, numbering and formats
6. Vendor feed updates change behaviour too
7. Package manager and repositories
8. Merges that drop lines
9. Code compiled for the first time
10. Space on small flash
11. Build environment and determinism
12. The old branch kept moving
13. Wrong claims in the plan itself
14. Process mistakes

## 1. Edits that landed where nothing runs them

- **Handler edits carried only into shell scripts.** The new build installs ucode
  wireless scripts; the shell files still exist in the tree, the patches applied, and
  none of the S1G and DPP logic was active. Found only when a device failed.
  *Look for:* for every script the fork edits, confirm the file is in the new image
  (unpack it) and is the one the system executes.
- **A fix that depended on a false premise.** A new board script was added to set Wi-Fi
  defaults because an old one "no longer ran"; in fact the premise was wrong and the new
  script overwrote the vendor's defaults on fresh installs. *Look for:* test the premise
  of every new script on an image before writing it.
- **Half-done decisions.** LuCI offered a fixed HaLow channel in the EU while the
  handler still refused it, so the access point did not start. A decision that spans
  two repositories needs both halves checked against each other.

## 2. Requests removed instead of ported

- An out-of-tree USB serial driver was gone from the new release; the port only removed
  the board's request, and the adapters had no driver. The mainline kernel had a driver
  under another package name. *Look for:* every removed line in a board configuration
  needs a statement of what replaces the function, or the owner's acceptance of the loss.
- Files the fork deletes on purpose came back with the stock import.
- The login banner showed upstream's release name next to the fork's version.

## 3. Upstream changed a default, an order or a limit

Each of these built cleanly and looked identical in a diff of the fork's own files.

- **Wireless handler loader never returned** with two handler scripts (an upstream bug,
  fixed only on the development branch): no interface came up at first boot.
- **Board files run in preinit, before modules load:** a USB Ethernet adapter no longer
  became the WAN at first boot, and the default hostname (which is also the HaLow SSID
  and mesh name) was built before the USB Ethernet existed.
- **No teardown before re-setup:** the old core tore a radio down before applying a new
  configuration when the handler asked for it; the new one ran setup again on a live
  radio.
- **Setup runs for disabled radios:** a disabled HaLow radio was still configured and
  reported up.
- **A 30 second limit on a handler run,** where the old core had none. A HaLow setup
  that reloads the driver can take longer and was then started again.
- **Radios set up one after another,** where the old core ran them side by side: the
  second radio waited for HaLow.
- **Radio numbering follows driver registration order,** because the configuration is
  generated from a hotplug event as each radio appears.
- **Non-numeric values in numeric options** (`txpower auto`) reached the handler as
  NaN; the old core left them out.
- **A handler receives only the options it declares:** an option the old shell scripts
  declared for everyone (`wmm`) was no longer passed to the Morse handler.
- **Default AP created disabled** on fresh installs.
- **An interface with two networks** joined the first network's bridge; the old release
  joined the last one's.
- **A mesh interface with `ssid` but no `mesh_id`** no longer used the ssid.
- **USB controller role:** a kernel module package began selecting dual-role mode
  wherever gadget support was on, so a port followed the device tree's role instead of
  always being a host.
- **DHCP client identity** changed; LuCI then wrote a new option on the first save of
  any interface, which defeated the fallback that kept the old identity.
- **Web server:** one client address may use at most 2 of 3 script slots (accepted).
- **Firewall:** the default WAN zone drops forwarded packets instead of rejecting them
  (no effect: the fork's wizard sets the policy itself).

*Look for:* read the new release's history for boot scripts, the wireless core, netifd,
base-files and the web server, and for each change ask what the fork's handlers and
daemons assumed. Then test the scenarios on the host (verification.md).

## 4. Scripts rewritten upstream: options lost or changed

Running the old shell scripts and the new ucode scripts on the same options and
comparing the generated hostapd and wpa_supplicant files showed differences in:
Interworking, Hotspot 2.0, the integrated RADIUS server, client isolation,
WPA-Enterprise, SAE, dynamic VLAN, IAPP, WPS, fast transition, HT40 for stations and
mesh, raw PSKs, RX-STBC and other radio capabilities, the per-interface beacon interval
and the WMM switch. Some were restored; some of the old behaviour had never worked
(hostapd rejected the old file) and was left; some upstream changes were kept on purpose.

*Look for:* never judge a rewritten script by reading it. Generate configurations from
both releases for a matrix of option sets and diff them. Then sort each difference into
restore, old-release bug, or upstream change to keep, and record all three lists.

## 5. Units, numbering and formats

- **MHz versus kHz:** upstream added a noise filter that compares a frequency in MHz
  with a value a fork patch returns in kHz. Noise read 0 on every radio using that
  backend. *Before "fixing" a caller, check the unit the helper returns.*
- **Kernel enum values:** a header added by a fork patch carried numbers from the old
  kernel's enum.
- **Generated configuration format:** static addresses were written as a CIDR list and
  the time zone with new fields; a fork daemon that reads address and netmask
  separately showed wrong values on a fresh install.
- **Configuration file names:** with the new wireless backports the Morse driver
  reports one radio, so a status reader looked for a hostapd file under a name the
  handler does not write, and encryption showed as unknown.
- **Icons and RPC names** that LuCI base renamed.

## 6. Vendor feed updates change behaviour too

Moving a vendor feed pin forward brought: different calibration file contents for
several board types, different camera encoder defaults, a removed USB power-save
default, a script that adds a web proxy entry for a package some boards do not have,
and a new driver parameter. *Look for:* diff the vendor feed between the old and new
pin and treat every changed default as a behaviour change to decide.

## 7. Package manager and repositories

- **Version strings** the new package manager rejects (vendor suffixes).
- **Tagged repositories** stopped the package manager from resolving dependencies in
  them: 50 to 60 packages per board became uninstallable.
- **A listed repository that does not exist** made every upgrade command refuse to run.
- **Same version as upstream** for packages the fork changes: the device could not tell
  the two builds apart.
- **An old feed override** kept a package years behind the release's version.
- **The fork's base package version** counts the fork's commits, so it sorts below
  upstream's.

*Look for:* run the package manager against each image on the host: update, list
upgradable, install a fork package that needs an upstream package, simulate an upgrade.

## 8. Merges that drop lines

Merging the vendor's LuCI branch into the new upstream branch silently lost an ACL
entry, a renamed function call and a list badge. Separately, two of the fork's own JSON
files turned out to be invalid, in the old release as well. *Look for:* after any merge, diff each
changed file against both parents, and run a syntax check over every JSON and
JavaScript file the fork ships.

## 9. Code compiled for the first time

A hostapd option the new release enables (DPP) compiled fork code that had never been
built: two event functions did not check that a ubus connection exists. The same option made the
scripts write a setting the old release never wrote. *Look for:* compare the build
configuration of patched packages (hostapd's `.config`) between releases; any newly
enabled feature activates fork code paths that have never run.

## 10. Space on small flash

On the NOR-flash boards the image must leave whole erase blocks for settings. During the
upgrade one board went from 27 blocks to 13 through a single package update, and at one
point sat 337 bytes below a block boundary, so a 600-byte fix cost a block. Report, for
every build of those boards, the blocks left and the bytes to the next boundary
(`scripts/nor-img-root.sh`), and tell the owner when a change costs a block. Larger
squashfs blocks were chosen once to win space back; that was the owner's decision.

## 11. Build environment and determinism

- **Group-writable files in images** from source trees checked out under umask 0002.
- **Go's build cache** survives `make clean` and filled the disk.
- **"auto" features** in a library made two builds of one commit differ.
- **Files that differ in every build** (LuCI cache tokens, Go build-ID notes, a
  per-build camera signing key, package records): verify that the difference is only
  that, every time (`scripts/compare-builds.sh`), instead of waving it through.
- **Build host tools missing** for a new target's boot loader; a host check passed
  falsely because its error text matched the search pattern.
- **`make download` returns 0** when a package's download failed; read the log.
- **Raw warning counts vary** between builds; compare the unique sets.

## 12. The old branch kept moving

Both old release branches received commits after the new branches were cut. They were
found only in the plan-versus-done review. *Look for:* before every sign-off,
`git log <branch point>..<old release branch>` in each repository.

## 13. Wrong claims in the plan itself

Several statements in the plan were false when written: that a tag left fork packages
installable (true only for packages with no upstream-only dependency), that two board
configurations set an option when five did, that "no patch warnings" meant exact
application (the builds had hunks applying with fuzz in four mac80211 patches and one
package patch; the words had only meant that no hunk failed). After those were
refreshed the build log was not searched again. When a vendor source update later made
a hostapd_s1g patch apply with fuzz 2, two steps reported, truthfully but too narrowly,
that no board patch applied at an offset. The hunk had landed in the right function,
which was confirmed only afterwards. `build-board.sh` now checks the build log itself.
Each was found by a later review that re-checked the claim instead of trusting it.
Correct such statements in place with a dated note; do not leave the old sentence
standing beside a new section that contradicts it.

## 14. Process mistakes

- **Guessing at device-side fixes** before checking the port (twice). The owner's
  answer: stop guessing, find the porting mistake.
- **Asking the owner to patch a device or an image by hand.** Build an image instead.
- **Rewriting a commit that had been built,** which orphaned the recorded results.
- **Dismissing a reviewer's finding** after thinking through one path. Think through
  every path before closing it; one "fixed" bridge selection was found to be wrong on
  the twelfth review pass.
- **Treating a subagent's report as checked fact.** It is a lead; verify it.
- **Listing a push as a pending step** when the owner had never approved pushing.
- **Trusting a check script because it printed OK.** The first version of the patch
  check looked up seven hunks of one Morse driver in the other driver's sources,
  because both packages carry the same patch file and the first that fitted was
  taken. Every line said OK. It was found only because the old and new reports
  named different patches for the same log lines. When a check is new, test it once
  against a case built by hand (here: both drivers' sources with their patch series
  applied in a scratch folder) and compare its counts with what `patch` itself
  printed.
- **Unbounded command output** (a sed range without an end, a grep over build logs)
  flooding the session. Always bound output.
