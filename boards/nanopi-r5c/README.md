# FriendlyELEC NanoPi R5C

**Status: builds, not yet tested on hardware.** Everything below the build
section comes from the board's device tree, FriendlyELEC's wiki and OpenWrt
forum reports. None of it has been run with OpenMANET on a NanoPi R5C yet.

## Building
From the root of the repository.

```console
./scripts/openmanet_setup.sh -i -b nanopi-r5c && make -j$(nproc) download && make -j$(nproc) V=sc
```

The Rockchip boot loader needs two build-host packages the other boards do
not: `python3-dev` and `python3-pyelftools`. They are in the dependency list
in the top-level README.

The output from the build will be located in `bin/targets/rockchip/armv8/`.
The image is `openmanet-<version>-nanopi-r5c-mm8108-usb-squashfs-sysupgrade.img.gz`.

## HaLow radio
The image carries the Morse Micro MM8108 driver in its USB form only. The
radio goes in the M.2 Key E socket as a card that uses the socket's USB 2.0
pins (for example the Gateworks GW16167), or in a USB port as a USB adapter.
There is no SPI or SDIO route on this board.

The image does not include a driver for an M.2 Wi-Fi card: the Key E socket
is expected to hold the HaLow radio.

If the M.2 radio does not show up in `lsusb` as `325b:8100`, check the
socket's W_DISABLE1# pin. The GW16167 wires that pin to the MM8108's reset
input. The kernel leaves it as an input with a pull-up (GPIO2_D2); the
vendor's own kernel drives it high.

## Bluetooth
The image carries the USB Bluetooth driver, BlueZ and BlueALSA, for
push-to-talk headsets as on the Raspberry Pi boards. The board has no
Bluetooth radio of its own, so this needs a USB adapter. Firmware is
included for Realtek RTL8761BU and RTL8761CU adapters. The ASUS adapter with
USB id `0b05:1bf6` is recognised by a kernel patch
(`target/linux/generic/pending-6.12/982-...`); `dmesg | grep -i rtl` shows
which chip it has and which firmware file was loaded.

## Ethernet
`eth0` is the LAN port and `eth1` is the WAN port, as in stock OpenWrt for
this board.

## Installing
The image is written to a microSD card or to the eMMC. The board starts from
the eMMC first and ships with FriendlyWrt there, so a freshly written SD card
is ignored unless the MASK button is held while power is applied, or the eMMC
boot loader has been erased. FriendlyELEC's wiki describes writing an image
to the eMMC:
[NanoPi R5C](https://wiki.friendlyelec.com/wiki/index.php/NanoPi_R5C).

Once OpenMANET is running, later versions install through the Web UI's
firmware update page.

The debug serial port is a 3-pin header, 3.3 V, 1500000 baud.

## Limits
- Power is 5 V over USB-C only. FriendlyELEC recommends 5 V / 2 A or more.
- Rated for 0 °C to 70 °C ambient.
- No expansion header: GPS is USB only, and the Raspberry Pi camera and HAT
  features do not apply.
