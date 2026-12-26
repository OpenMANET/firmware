---
name: openwrt-distro-upgrade
description: Method, checklists and tested scripts for moving the OpenMANET firmware to a new OpenWrt release, for example 24.10 to 25.12, a later point release, or the next major one (the method also fits other OpenWrt forks that carry their own patches, feeds and board configurations; the scripts assume OpenMANET's layout). Use this whenever the work involves rebasing or porting the fork onto a new OpenWrt tag, bumping the kernel, mac80211 or a feed pin, porting or dropping carried patches, moving the Morse Micro HaLow drivers, hostapd_s1g or calibration files to a new release, adding or re-validating a board on the new base, rebuilding all boards after a change, or working out why something that worked on the old release does not work on the new one. Also use it for "is the upgrade complete?", "what did the upgrade break?", "review the port", and for release-readiness questions about a distribution upgrade, even when the user does not say "upgrade".
---

# OpenWrt distribution upgrade for OpenMANET

This skill holds what the 24.10 to 25.12 upgrade (OpenMANET 1.9 to 1.10) taught. Read it
before planning or continuing any distribution upgrade of the fork.

## The one lesson that shapes everything else

The port itself took 23 steps and ended with every board building cleanly. The first image
then failed to bring up a single network interface on a device. Eleven more steps of
review found more than fifty further differences from the old release, none of which a
build could show: the wireless scripts had been rewritten in another language upstream, the
boot order had changed, radios were set up one after another instead of side by side,
default values had moved, and several carried edits had landed in files the new release
no longer installs.

So treat the work as two jobs of about equal size:

1. **Port:** get every carried change onto the new base and every board building.
2. **Prove equivalence:** show, with evidence, that a device running the new release
   behaves like one running the old release, and give every difference a named cause.

A clean build, a patch that applies, and "the same lines as before" are each necessary
and none of them is evidence that a feature works. Plan time for job 2 from the start,
and build the old release's reference images during the research phase: they are the
measuring stick, and the research needs them too.

## Ground rules

These came from the project owner during the 25.12 work. They are standing rules for this
kind of task; each has a reason, and the reason tells you how to apply it to cases the
rule does not name.

- **No assumptions. Every claim is checked.** State a thing as fact only after reading
  the file, running the command or testing the behaviour. Say what was checked and what
  was not. The owner cannot review a 10,000-file port line by line and relies on the
  claims being true; one wrong claim costs more trust than ten open questions.
- **When a claim proves wrong, correct it where it was made.** Re-verify, fix the plan
  text in place with a dated note, and record the correction in project memory. A plan
  that silently keeps a false statement misleads the next session.
- **When something fails, first ask whether the port caused it.** Do not propose
  workarounds, new settings or device-side patches until the port has been checked for a
  mistake in that area. In 25.12 the first-boot failure, the Wi-Fi defaults and the
  missing noise readings were all port defects or missed upstream changes, and guessing
  at device-side fixes wasted the owner's time. See "When a device misbehaves" below.
- **Preserve the old release's behaviour.** Anything that worked must still work, the
  same way. Restoring old behaviour is pre-approved; changing it needs the owner's
  decision. When upstream changed a behaviour, present it plainly with a recommendation
  (keep upstream's, or restore the old) and let the owner choose.
- **Patch policy.** A carried patch may be dropped only if upstream already contains it
  or it has no function. A patch needed for Morse Micro operation is ported. A custom
  patch outside the normal OpenWrt patches is ported and kept. Record the evidence for
  every drop.
- **All Morse Micro functionality must keep working.** Understand every dependency
  between the fork and Morse Micro before touching it (`references/morse-micro.md`).
- **Every board must build in the build environment** (the machine the session works
  on, with the commands CI uses) before the work counts as successful, each from a
  clean target build, at the same commits.
- **Do not defer minor issues.** Fix them when found. A small defect left for later is
  forgotten, and the review that finds it again costs more than the fix.
- **Git stays local.** No push and no pull request without the owner asking for it, and
  never list pushing as a pending step. No commit or PR message carries an attribution
  line (Co-Authored-By, "Generated with", an assistant's name). Ported commits keep their
  original author. `scripts/check-commits.sh` checks a range.
- **Secrets.** Never print a private key (the APK signing key, a build key). Check a
  key's presence and permissions, not its contents.
- **Keep project memory current.** Load the standing rules and environment notes at the
  start of every session and save decisions, corrections and step results as they
  happen (`references/records.md`). Sessions get summarised; what is not saved is lost.

## Phases

Work through these in order. Each phase ends with something the owner can read.

### 0. Load context and interview

Read project memory, the previous upgrade's plan document
(`docs/openwrt-<version>-migration.md` in the firmware repo) and the repository state.
`references/project-map.md` says which repositories, branches, feeds and board folders
exist and where the last upgrade kept its evidence; check it against the repositories.
If no memory service is connected, the plan document and the local memory folder are
the record. Then interview the owner on the decisions only they can make: the upstream tag, branch
names, the version strings, which boards must build, the sign-off condition, the upgrade
path that must work (sysupgrade from the old release keeping settings), what may be
deleted on the build machine, and whether anything may be pushed. Record the answers in
the plan's decisions table with their date and, where given, the owner's own words.

### 1. Research before recommending anything

Do not port first and discover later. For each question in
`references/research-checklist.md`, find the answer in the new release's sources and
record the evidence (file and line, commit, or a test's output). The checklist covers:
what the fork changed versus upstream drift, every carried patch's fate, kernel and
wireless stack compatibility of the out-of-tree drivers, the package manager and
version-string rules, repository and signing setup on the device, the sysupgrade path,
packages each board loses or gains, per-board patches, LuCI, vendor feeds, CI, and
Morse Micro end to end.

Build the old release's reference images in this phase: every board, with
`scripts/build-board.sh`, in a build tree and download folder of their own (never the
tree the new release will be built in: host tools and toolchains of two releases must
not mix). Unpack a stock image of the new release as well, to see which files it really
installs.

Two research habits paid off most:

- **Read what upstream rewrote, not only what it patched.** A subsystem that moved from
  shell to ucode, or from one daemon to another, carries none of the fork's edits even
  when the old files still exist in the tree and the patches still apply to them.
- **Read the new release's commits that touch the fork's areas** (boot order, wireless
  core, netifd, base-files, hostapd scripts, LuCI). Most of the differences found later were
  ordinary upstream commits that changed a default or a sequence.

### 2. Write the plan and get it approved

One document in the firmware repo. Ask where the owner reads it: in 25.12 that was a
hosted copy, which then has to be kept in step with the file (`references/records.md`).
Sections, in the layout `references/records.md` gives: status line, branches table,
decisions, verified findings, research still to do, research results (one subsection
per question), port progress (one table row per step), then one subsection per review.
Every decision
the owner must make gets an ID, the options, the evidence and a recommendation.
Wait for approval of the plan as a whole before porting.

### 3. Port in ordered, reviewable commits

Follow `references/port-order.md`. In short: import the stock release as one commit
that is byte-identical to the tag; then one commit per customization area, wireless
stack first, targets next, feeds, boards and CI last; the packages feed and LuCI on
their own branches. For every carried patch, refresh it so it applies exactly, compile
the package, and note what was checked. Bump `PKG_RELEASE` whenever a package's
contents change. `references/port-order.md` also says how to compile a package before
the board configurations exist on the new branch.

### 4. Build every board

Use `scripts/build-board.sh` in a build tree that is separate from the tree being
edited (it resets its tree and refuses one that is not marked for it). One board after
another, each from a clean target build, all at the same commits, into a new output
folder for every rebuild round. Do not commit to the firmware or packages branches
while builds run. A board counts only when the build returns 0, the setup script's
patches applied exactly, no patch applied with fuzz or failed during the build, every
hunk that applied at an offset landed in one unambiguous place
(`build-patch-warnings.txt`), and the image contains what the board configuration
promises (`references/verification.md`).

### 5. Compare with the old release

Compare the old release's reference images (phase 1) with the new images, file by file
with `scripts/compare-builds.sh` and by behaviour with host harnesses
(`references/verification.md`; worked examples in `examples/`). Every difference needs a
cause: an intended change, an upstream change the owner accepted, a pre-existing defect
of the old release, or a defect to fix. `references/pitfalls.md` lists the kinds of
difference the 25.12 upgrade produced and how each was found; read it before this
phase, because knowing where the last upgrade broke is the fastest way to look in the
right places.

### 6. Review, fix, rebuild, repeat

Review in independent passes that start from the sources and the images, not from
earlier conclusions. Check every finding again before accepting it. Then:
fix, re-run the affected checks, rebuild every board, and compare the new images with
the previous build to prove that only the fix changed. Record each finding with its
cause, its class (porting mistake, missed upstream change, pre-existing, accepted) and
its fix. When the owner asks whether the work is complete, check the plan item by item
against what was done before answering.

### 7. Hardware tests and release blockers

Nothing here can be closed from the build machine. Keep a numbered hardware test list
in the plan and state plainly, in every status report, which tests have not run. List
the release blockers that are outside the port (package publishing, storage decisions,
secrets the owner must load) and do not mark the upgrade done while they are open.

## Smaller jobs

Not every request is a full upgrade. Use the same rules and evidence, and only the
phases the change needs:

| Job | What to do |
| --- | --- |
| A later point release of the same OpenWrt series (25.12.7 to 25.12.8) | Read the commits between the two tags that touch what the fork changes or builds (research-checklist.md, sections 1 and 2). Merge or rebase onto the new tag as the owner prefers, move the upstream feed pins to the ones the tag names, refresh carried patches, then phases 4 and 6: build every board and compare with the previous build. Every changed file needs a cause, and here the cause is usually a named upstream commit |
| A kernel or mac80211 (backports) version bump inside a release | As a point release, for that area: read upstream's changes to the files the fork patches, refresh the carried patches (`port-order.md`, steps 4, 10 and 11), check the Morse drivers still build against it with the same module parameters (`references/morse-micro.md`), then build every board and compare. Kernel module magic changes, so every out-of-tree module is rebuilt and checked in the image |
| Moving a feed pin, LuCI, or a package version | The step-34 pattern of the 25.12 plan: list what the new pin brings, read the commits that touch the fork's packages, change the pin in one commit, then build every board and compare with the previous build |
| A new Morse Micro driver or software release | `references/morse-micro.md` first (the versions must move together), then refresh the fork's patches on the new sources, build every board and compare. `build-patch-warnings.txt` shows patches that now need a refresh |
| A new board | `references/new-board.md`, then phases 4 and 6 for all boards, because shared configuration changed |
| "Is it complete?", "what broke?", a review | Phase 6, and the plan-versus-done accounting of `references/verification.md` |
| A device misbehaves | The next section |

## When a device misbehaves

Field reports arrive as symptoms ("no address on first boot", "mesh links but passes
no traffic"). Work in this order, and say which step you are at:

1. **Reproduce the reasoning, not the device.** Ask for the smallest useful output
   (`logread`, `ubus call network.wireless status`, `iw dev`, `dmesg` for the driver).
2. **Diff the area against the old release.** List every file in that area that the
   fork changes, and compare old and new line by line, including files upstream
   replaced. Was a carried edit put in a file the new build does not install? Did
   upstream change a default, an order or a timeout here?
3. **Test the hypothesis on the host** with the image's own files: run the script,
   feed the parser, compare generated configuration files. Most 25.12 defects were
   reproduced without hardware this way.
4. **Only then propose a fix**, in the port, and rebuild. If the owner needs a
   diagnostic image, build one from a commit that can be removed afterwards; do not ask
   them to patch a device by hand.

If no porting mistake is found, say so, say exactly what was compared, and ask for the
specific output that would separate the remaining causes. Do not present a guess as a
finding.

## Reporting to the owner

Lead with the outcome. Say what was verified and how, and what was not. Report defects
simply: what is wrong, what it affects, the recommendation. Put a question that needs
the owner's decision in its own final paragraph. Give copy commands with the build
machine's IP address, not its hostname (look the address up on the machine; a memory
service may have redacted it). Convert relative dates to absolute ones in anything that
is saved.

## Bundled scripts

All take paths as arguments and write only under the folders given to them (plus
short-lived temporary files). Two kinds replace what is there, and each refuses a
folder it was not meant for: `build-board.sh` discards uncommitted changes in its build
tree (which must be marked, see the script's header), and the unpack scripts replace
their output folder. Run Python that reads build outputs or downloaded files with
`-I`. Each script's usage is in the comment at its top. The scripts are written for
this fork's layout (`scripts/openmanet_setup.sh`, `boards/`, the sysupgrade image
names, MBR disk images and ramips NOR images); another fork or a board with another
image layout needs them adapted.

| Script | Use |
| --- | --- |
| `scripts/build-board.sh` | Clean build of one board at the firmware repo's HEAD in a separate build tree; saves logs, `.config`, the kernel config, feed commits, the setup script's patch warnings, the build's patch warnings and the outputs |
| `scripts/patchcheck.py` | Every patch hunk that applied with an offset or fuzz during the build, matched to its patch file, and (while the build folders exist) whether it landed in one unambiguous place. `build-board.sh` runs it |
| `scripts/compare-builds.sh` | Compares two builds of a board, of the same release or of the old and the new one: patches, configs, feeds, manifests, compiler warnings, the bytes before the root partition, and every file of every image; checks the files that differ in every build and lists the rest, with mode, type and link changes |
| `scripts/img-root.sh`, `scripts/nor-img-root.sh` | Unpack the root file system of an MBR disk image (`.img.gz`) or a ramips NOR sysupgrade image (`.bin`, also reports the erase blocks left for settings) |
| `scripts/apkdb-diff.py` | Package-level difference of two images' package databases (apk, or opkg for a 24.10 image) |
| `scripts/tarcmp.py`, `scripts/goid.py`, `scripts/modchk.py`, `scripts/prefix.py`, `scripts/profiles-diff.py`, `scripts/warnset.sh` | The single checks `compare-builds.sh` runs, usable on their own |
| `scripts/check-commits.sh` | No attribution lines in a commit range; lists commits by other authors |
| `scripts/gitenv.sh` | Source it for git network commands in a build: the same URL rewrite as CI, for one process, without touching the global git config |
| `scripts/cmpdoc.py`, `scripts/decode-export.py` | Keep the plan document in the repo and a hosted copy in step (`references/records.md`) |

`examples/` holds harnesses and analysis scripts exactly as they were used in the 25.12
work. They have that session's paths written into them and are not maintained: read
`examples/README.md`, then copy and adapt the one that fits.

## Reference files

Read the one the current phase needs.

| File | Read it when |
| --- | --- |
| `references/project-map.md` | First: repositories, branches, feeds, board folders, where evidence and memory were kept |
| `references/research-checklist.md` | Starting an upgrade, or checking that the research is complete |
| `references/port-order.md` | Porting: the commit sequence and what to check in each area |
| `references/pitfalls.md` | Before comparing with the old release, when reviewing, and when a device misbehaves |
| `references/verification.md` | Building, checking images, writing host harnesses, running review passes |
| `references/morse-micro.md` | Anything that touches HaLow: drivers, hostapd_s1g, netifd-morse, calibration files, the Morse feed |
| `references/new-board.md` | Adding a board or re-validating one on the new base |
| `references/records.md` | Plan document layout, project memory, the hosted copy, commit rules, build-machine quirks |
| `examples/README.md` | Writing a host harness or an analysis script: what the 25.12 work used |
