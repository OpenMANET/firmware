# Adding or re-validating a board

From adding the NanoPi R5C (Rockchip RK3568, MM8108 over USB) during the 25.12 work.
The same questions apply when checking that an existing board still fits a new release.

## Research first, and give the owner a decision

Before any change, find out and present:

- **Upstream support:** is there an official profile on the release the fork uses, on
  the same kernel? Has the fork changed that target or its boot loader recipe?
- **Hardware facts** from the vendor's documentation and the kernel's device tree:
  storage, Ethernet chips, USB hosts, expansion sockets and which signals they carry,
  power, debug serial settings, operating temperature.
- **How the radio attaches** and what that needs: a USB radio needs no device-tree
  entry; SDIO and SPI radios need nodes and GPIO line names. For a card in a socket,
  read how the card wires its reset and disable pins and what the board's device tree
  does with those pins. State what is unverified until it runs on the board (pin
  behaviour, mechanical fit).
- **What other users report** on the release (forum threads): install problems,
  throughput, temperatures.
- **A trial build** of a complete image, and what it contained.
- **The risks and a hardware test list.**

Then ask the questions only the owner can answer: which radio and how attached, whether
they have the board to test, which release it lands in, whether it needs a second radio.
Mark it "builds, not yet tested on hardware" everywhere until the tests have run.

## What a board consists of

| Where | What |
| --- | --- |
| `boards/<board>/` | The board configuration (`target_diffconfig`), links to the common option sets it uses, a README with status, build command, image name, install notes and limits |
| `patches/<board>/` | The general per-board patch set (copy the set of the closest existing board) |
| The target's image recipe | A device profile with the fork's image naming, next to the stock one, keeping the stock board name in `SUPPORTED_DEVICES` |
| The boot loader recipe | The new profile added to the device list of the board's boot loader, when the target builds one per device |
| The packages feed | A board package (`bsp-<board>`) for what only this board needs |
| CI | A pull-request workflow and a release job; a new package architecture if the board is the first of its kind; any build-host packages the target needs |
| Documentation | The README's hardware table |

Check that nothing an existing board builds was changed: `git diff --stat` between the
previous tip and the new one should touch only the new folders, the target's image
recipe, the boot loader device list, CI and README. Then rebuild every existing board
and compare with the previous build (`scripts/compare-builds.sh`); the only difference
in their configuration is the new board package, not selected.

## Traps met

- **Device packages are built but not installed.** The fork's boards build one root
  file system per target, so a package named only in the device profile is compiled as
  a module package and left out of the image. The first image had no Ethernet driver.
  Name every needed package `=y` in the board configuration, then confirm it in the
  image's package database.
- **Morse's chip-reset service on a board with a USB radio.** It unbinds the first
  SD/MMC host controller and expects a reset GPIO line. On a board whose SD/MMC
  controllers are its storage and which has no such line, it would disconnect storage at
  every boot. The board package replaces the script before the service runs and removes
  its start link, and does so again after an upgrade brings the original back. Test the
  package's script against the image's own copy of the reset script.
- **Build-host tools.** A boot loader build can need Python modules and headers the
  other boards never needed. A host check can pass falsely. Read the first failing line
  of the build log, not the summary.
- **Environment variables do not reach package builds.** The build system unexports
  variables such as `C_INCLUDE_PATH`; a host include path has to be passed through the
  package's own make flags, in the build tree only. `PRE_SETUP_HOOK` of
  `scripts/build-board.sh` runs a script in the build tree for exactly this, after the
  tree is reset and before the setup script.
- **Network roles.** If the target's stock board file already assigns LAN and WAN for
  the board, the board package needs no Ethernet file. Read the stock file in the image
  and say which port is which in the README.
- **Install path.** A board that boots from internal storage first ignores a freshly
  written card unless a button is held or the internal boot loader is erased. Put it in
  the README.
- **Driver choice.** When users report variable results with the mainline driver for a
  chip and a vendor driver package exists, note it as an option and test before
  switching.

## Checks on the new board's image

Everything in verification.md section 4, and specifically: the boot loader magic at its
sector; partition sizes; the radio driver's USB ID table entry; the calibration file the
handler would choose; the Ethernet driver and its firmware files; kernel built-ins for
USB hosts and storage controllers; the board package's files byte-identical to the
repository; its service ordered before the one it disarms; the package set compared
with the closest existing boards, with every missing package explained.

## Hardware tests for a new board

Boot from each storage device with all storage still present afterwards; the radio
enumerates and comes up with the right calibration file; a mesh link to an old-release
node and a new-release node passes traffic; each Ethernet port has its role and keeps it
after a restart; an upgrade from one image to the next keeps settings and keeps the
board package's fixes in force; the radio survives a restart and a power cycle; sustained
transmit at full power with no USB disconnect; Ethernet throughput.
