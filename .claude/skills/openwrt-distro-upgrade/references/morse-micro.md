# Morse Micro (HaLow) dependencies

All Morse Micro functionality must keep working across an upgrade. HaLow touches more
layers than any other feature of the fork, and most of the 25.12 defects were on one of
these layers. Trace each one on the new release before changing anything, and check each
one in every image afterwards.

## The layers, and what to check on each

| Layer | What the fork carries | Check on a new release |
| --- | --- | --- |
| Kernel | A generic patch that gives `DEV_COREDUMP` a prompt, so Morse's coredump support can enable it; target patches for the Pi boards (SDIO, SPI, overlays); `gpio-line-names` entries such as `MM_RESET` in the Pi overlays and in the device trees of the boards with a soldered radio | The symbol still exists; overlays compile; the line names are present on every board whose radio is on SDIO or SPI |
| mac80211 (backports) | Morse's S1G patch series and the fork's own patches | Every patch applies exactly; compile with no new warning; vendor's version of a patch for the new base if one exists |
| Other Wi-Fi drivers | Morse's mt7603 patches and the fork's mt76 patches | Functions the patches edit still exist |
| Driver | `kmod-mm6108` and `kmod-mm8108`, built from the fork's own recipes in the packages feed, with the fork's patches | Builds against the new kernel and backports; module parameters (none lost, defaults unchanged); USB, SDIO and SPI variants; vermagic in the image |
| Chip firmware and calibration (BCF) files | Firmware per chip; `morse-board-config` calibration files from the Morse feed, kept at the same release as the firmware by a board patch that sets the feed's version file | Every board type gets its file. Compare the file list and the bytes with the old release: a newer set changes calibration for existing devices, which the owner must accept |
| hostapd_s1g, wpa_supplicant_s1g | Morse's hostap fork with Morse's and the fork's patches and ubus files | Patches the new Morse release already contains are dropped with evidence; build options compared with the old build's `.config` |
| morse_cli, smart_manager | Built from the fork's recipes | The commands the fork's scripts and LuCI pages call still exist with the same output: `channel`, `stats`, `ampdu`, `li`, `set ack_timeout_adjust`, `hw_version`, `duty_cycle airtime` |
| netifd | Morse's netifd patches; the wireless core's behaviour | See "The handler and the wireless core" |
| netifd-morse (`morse.sh`) | The HaLow wireless handler, the calibration file choice, channel and region migrations | Declares every option it uses; picks the right BCF per board type and for USB radios; the wireless core can load it (the core runs each handler script with `dump` to read its option declarations: run the image's loader on the image's handler scripts, as in `examples/handler-loader/`) |
| hostapd (stock) scripts | Morse's and the fork's edits for S1G and DPP | In the scripts the image installs (ucode), not only the shell ones |
| iwinfo | The fork's merged iwinfo with Morse's patches, installed from the fork's feed | `iwinfo` works for every script and for openmanetd: hwmode, noise, encryption, channel on a HaLow radio |
| rpcd | Morse's S1G patches | `iwinfo` over ubus reports HaLow modes |
| uhttpd | Morse's reverse-proxy patch | Proxy entries only for services the board has |
| LuCI | Morse's LuCI branch merged with upstream; the fork's HaLow pages, channel map and region rules | LuCI and the handler agree on what is allowed per region and mode |
| morse-bundle | Boot services and defaults from the Morse feed | See "Boot services" |
| Regulatory data | morse-regdb and its migration | Channels stored by the old release are still valid or are migrated |
| Board packages | Per-board BCF defaults, fixes for boards where a Morse service does not fit | Each board's package still does what it did |

## Version alignment

- The driver, chip firmware, calibration files, `hostapd_s1g`, `wpa_supplicant_s1g`,
  `morse_cli` and `smart_manager` move together to one Morse release per chip family.
  A calibration file set from another release than the firmware is a mismatch.
- The Morse feed has a pin. Moving it changes userspace packages and defaults taken
  from the feed (camera defaults changed this way in 25.12). Diff the feed between pins.
- The fork's feed is listed before the Morse feed so its packages replace same-named
  ones. Keep that order.
- When moving to a newer Morse release, list which of the fork's patches the release
  now contains (drop them), which need a refresh, and any new module parameter.
  The fork's patches for the driver and for `hostapd_s1g` and `wpa_supplicant_s1g` are
  applied during the build, so a patch that no longer fits exactly does not fail: it
  applies at an offset or with fuzz and only the build log says so. After every Morse
  source update read `build-patch-warnings.txt` of a board build (verification.md
  section 3). In 25.12 the move to Morse's 2.3.1 sources left one patch
  (`421-check-ifstate-on-dpp-pb`, present in both packages) applying with fuzz 2; it had
  landed in the right function and was refreshed once it was noticed. The two packages
  carry the same patch files: refresh both copies together.
- Morse publishes its own OpenWrt tree and LuCI branch. When they have a branch for the
  new base, take Morse's versions of Morse's patches from there instead of re-porting
  the old ones by hand.

## The handler and the wireless core

`morse.sh` was written for the wireless core of the release it shipped with. The 25.12
core differed in ways that only showed on devices:

- It asks to be torn down before a configuration change (`reconf=0`); the new core had
  no such step and ran setup on a live radio. The handler reloads the driver during
  setup (remove, reload, a pause), so order matters.
- The new core ran setup for a disabled radio; the handler checked only the
  interface-level switch.
- The new core stops a handler run after a fixed time and starts it again. HaLow setup
  with a driver reload can exceed it. The fork gives Morse radios a longer limit; the
  real time on hardware should be measured.
- The new core sets radios up one after another. With a second radio on the board, that
  radio waits for HaLow, and a longer HaLow limit makes the wait longer. The fork runs a
  Morse radio's setup beside the others, as the old core did. A fix for one of these
  points can make another worse: test them together.
- The core passes a handler only the options it declares.
- A core component can fail outright with a second handler installed (the loader hang).
  Stock OpenWrt has one handler, so upstream testing does not cover this.

For the next release: read the core's source for each of these, then run the wireless
core scenarios on the host (verification.md) with both handlers installed.

## Boot services

- **`morsechipreset`** (from morse-bundle, early in boot) resets the chip through a GPIO
  line named `MM_RESET` and unbinds and rebinds the first SD/MMC host controller. It is
  written for SDIO radios. On a board where the radio is on USB and the SD/MMC
  controllers are storage, it would disconnect storage at every boot. Board packages for
  such boards replace the script before the service runs; a new board of that kind needs
  the same (new-board.md).
- **The default hostname** is built at first boot and doubles as the HaLow SSID and mesh
  name. It depends on a network device existing at that moment, which depends on the
  boot order.
- **Scripts that assume optional packages** (a web proxy entry for a terminal service)
  need a guard on boards without the package.
- **Module load line:** the country parameter and, on some boards, crystal
  initialisation, in `/etc/modules.d`.

## Calibration files

- The handler picks the file from the chip's board type, with a fixed file for a USB
  radio whose board type reads 0. Some boards carry their own file in their board
  package.
- Check, for every board and every board type the product ships, that the file the
  handler would pick exists in the image.
- When the set changes between releases, list which entries changed bytes and for which
  hardware, and let the owner decide.

## Regions and channels

- Region rules live in both LuCI and the handler. After any change, test each region
  and mode pair that the product supports in both.
- Stored channels and widths from the old release may be invalid on the new one; the
  migration must cover every hand-over path of kept settings and every lost channel.

## What cannot be checked without hardware

Driver load and chip start-up, association, mesh peering with old-release nodes,
encryption between releases, throughput, statistics from the chip, driver reload time,
and a second radio coming up alongside HaLow. Keep these on the hardware test list and
say in every report that a new Morse release "has not run on hardware" until it has.

## Reference integrations

Hardware vendors that support Morse radios publish their own integration (Gateworks:
a wiki page per radio card and a feed branch per OpenWrt release). Read them for the new
base: which kernel options they set, which calibration file a card uses, how the card's
reset pin is wired.
