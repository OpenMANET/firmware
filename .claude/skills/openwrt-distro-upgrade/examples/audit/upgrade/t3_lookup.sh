#!/bin/bash
# usage: t3_lookup.sh
# Runs each image's own regulatory lookup (_get_regulatory in /lib/netifd/morse/morse_utils.sh l.49, sourced by the Morse netifd
# handler /lib/netifd/wireless/morse.sh l.6 and called at its l.1100/1159) in the sandbox for a list of country/channel pairs: rc=0 means the image's regdb has that channel.
. "$(dirname "$0")/env.sh"
for sb in sim-19f-rpi4-mm6108-spi-def sim-110u-rpi4-mm6108-spi-def-B1; do SB=$W/sb/$sb
  for cc_ch in "DE 2" "DE 1" "GB 6" "GB 5" "KR 5" "KR 2" "SG 38" "SG 36" "AR 30" "FL 1" "LI 1" "US 42" "AU 44" "JP 13"; do set -- $cc_ch
    r=$($W/sbx/run.sh $SB -c ". $SB/lib/functions.sh; . $SB/lib/netifd/morse/morse_utils.sh; _get_regulatory $1 $2 '' '' '' >/dev/null 2>&1; echo \"rc=\$? center_freq=\$center_freq\"" 2>&1 | tail -1)
    echo "$sb: country=$1 channel=$2 -> $r"
  done
done
