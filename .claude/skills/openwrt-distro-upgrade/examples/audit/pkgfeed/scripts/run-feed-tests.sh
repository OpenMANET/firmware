#!/bin/sh
# Copies the in-scope part of the 1.10 feed into $W/testsb/pk110 and runs its host tests there. Output: out/feed-tests.txt
W=$(cd "$(dirname "$0")/.." && pwd); . "$W/env.sh"; SB=$W/testsb; rm -rf "${SB:?}/pk110" "${SB:?}/tmp"; mkdir -p $SB/pk110 $SB/tmp $SB/shim
for d in boards lang lib multimedia net openmanetd routing utils; do cp -a $P110/$d $SB/pk110/; done; rm -rf "${SB:?}/pk110/utils/iwinfo"
printf '#!/bin/sh\n# test shim: rg -q PATTERN FILE -> grep -Eq\nexec grep -E "$@"\n' > $SB/shim/rg; chmod +x $SB/shim/rg
export TMPDIR=$SB/tmp; cd $SB/pk110
{
for f in boards/*/tests/*.sh utils/adsbtocot/tests/*.sh; do sh=$(head -1 $f | grep -q bash && echo bash || echo sh)
  ( cd $(dirname $f) && timeout 120 $sh ./$(basename $f) >/dev/null 2>&1 ); echo "rc=$?  $f"; done
( cd utils/adsbtocot/tests && PATH=$SB/shim:$PATH timeout 60 bash ./test_99_adsb_defaults.sh >/dev/null 2>&1 ); echo "rc=$?  utils/adsbtocot/tests/test_99_adsb_defaults.sh (with rg shim)"
for f in boards/bsp-bcm271x/tests/*.py multimedia/camera-onvif-server/tests/test_ports.py routing/openmanet_mesh11sd/tests/test_batman_halow_forwarding.py utils/halow-scanner/tests/test_radio.py; do
  o=$( cd $(dirname $f) && timeout 180 python3 -I ./$(basename $f) 2>&1 ); echo "rc=$?  $f : $(echo "$o" | grep -E '^(Ran|OK|FAILED|PASS)' | tr '\n' ' ')"; done
[ -x $SB/bin/uci ] && { o=$( cd routing/openmanet_mesh11sd/tests && UCI_BINARY=$SB/bin/uci timeout 120 python3 -I ./test_batman_halow_forwarding.py 2>&1 ); echo "rc=$?  routing/openmanet_mesh11sd/tests/test_batman_halow_forwarding.py with UCI_BINARY : $(echo "$o" | grep -E '^(Ran|OK|FAILED)' | tr '\n' ' ')"; }
( cd multimedia/bluez-alsa && timeout 120 python3 -I ./test_adapter_registration.py /home/corey/dl-25.12/bluez-alsa-4.3.1.tar.gz >/dev/null 2>&1 ); echo "rc=$?  multimedia/bluez-alsa/test_adapter_registration.py"
echo "--- mutation checks (script under test broken on purpose; rc must be non-zero)"
mut() { M=$SB/mut/$1; rm -rf "${SB:?}/mut/$1"; mkdir -p $M; cp -a $SB/pk110/boards $M/; b=$(sha256sum < $M/$3); sed -i -e "$4" $M/$3; [ "$b" = "$(sha256sum < $M/$3)" ] && { echo "NOT-APPLIED $1"; return; }
  t=$M/$2; sh=$(head -1 $t | grep -q bash && echo bash || echo sh); case $t in *.py) ( cd $(dirname $t) && timeout 120 python3 -I ./$(basename $t) >/dev/null 2>&1 );; *) ( cd $(dirname $t) && timeout 120 $sh ./$(basename $t) >/dev/null 2>&1 );; esac; echo "rc=$?  mutation $1 -> $2"; }
mut bd-untouched boards/bsp-common/tests/test_board_defaults.sh boards/bsp-common/files/openmanet-board-defaults 's/conffiles_static/conffiles_staticX/'
mut cf-url boards/bsp-common/tests/test_custom_feeds.sh boards/bsp-common/files/uci-defaults/15_openmanet_custom_feeds 's|packages-repo|packages-repoX|'
mut dup-morse boards/bsp-common/tests/test_duplicate_morse_wifi.sh boards/bsp-common/files/uci-defaults/98-disable-duplicate-morse-wifi 's/morse/mac80211/'
mut restored-marker boards/bsp-common/tests/test_restored_wireless.sh boards/bsp-common/files/preinit/81_openmanet_restored_wireless 's/95-morse-wireless-defaults/95-morse-wireless-defaultsX/'
mut setupwifi boards/bsp-bcm271x/tests/test_setup_wifi.sh boards/bsp-bcm271x/files/uci-defaults/94_openmanet_setup_wifi "s/disabled='0'/disabled='1'/"
mut hl2-psk2 boards/bsp-halowlink2/tests/test_board_defaults.sh boards/bsp-halowlink2/files/uci-defaults/99_halowlink2_defaults "s/encryption='psk2'/encryption='none'/"
mut hd01-bcf boards/bsp-ht-hd01-v2/tests/test_board_defaults.sh boards/bsp-ht-hd01-v2/files/uci-defaults/99_ht-hd01-v2_defaults 's/bcf_HD01_v2.bin/bcf_other.bin/'
mut raven-type boards/bsp-raven/tests/test_board_wifi.sh boards/bsp-raven/files/board.d/03_openmanet_wifi 's/= "mac80211" \] || continue/= "mac80211" ] || true/'
mut venice-marker boards/bsp-venice/tests/test_board_wifi.sh boards/bsp-venice/files/board.d/03_openmanet_wifi 's|/tmp/openmanet-restored-wireless|/tmp/openmanet-restored-wirelessX|'
mut gpsboard boards/bsp-bcm271x/tests/test_gps_board.py boards/bsp-bcm271x/files/board-defaults/etc/config/gpsd 's/option/optionX/'
} > $W/out/feed-tests.txt 2>&1
cat $W/out/feed-tests.txt
