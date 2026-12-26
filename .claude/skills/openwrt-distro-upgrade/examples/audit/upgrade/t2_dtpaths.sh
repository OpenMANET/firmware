#!/bin/bash
# usage: t2_dtpaths.sh <old.dtb> <new.dtb>
# Compares what decides the sysfs path of a radio: node names of bus controllers (mmc/sdio/spi/usb/pcie/wifi),
# their reg/ranges/compatible/status, the ranges of / and of bus parents, and /aliases.
. "$(dirname "$0")/env.sh"
f() { python3 -I $A/tools/fdtdump.py --no-phandle "$1" | grep -E '^/aliases |^(/[^ ]*)?/[^ /]*(mmc|sdio|sdhci|sdhost|emmc|spi|usb|pcie|pci|wifi|wmac|wlan)[^ /]*(/[^ ]*)? (\{|reg =|ranges =|compatible =|status =)|^(/|/soc|/soc@0|/scb|/palmbus@[0-9a-f]+|/soc@0/bus@[0-9a-f]+) (ranges|#address-cells|#size-cells) ='; }
diff <(f "$1") <(f "$2")
