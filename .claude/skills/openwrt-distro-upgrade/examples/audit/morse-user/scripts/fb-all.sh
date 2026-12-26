#!/bin/bash
# fb-all.sh : run the first-boot simulation for all 9 images on both sides, several variants; then compare.
. "$(dirname "$0")/../env.sh"
cd $W
run() { # name env...
  local name=$1; shift
  for im in $IMGS; do for v in 19 110; do
    env "$@" scripts/fb-run.sh $v $im fb/res/$v.$im.$name > fb/res/$v.$im.$name.log 2>&1 || echo "RUNFAIL $v $im $name"
    [ -s fb/res/$v.$im.$name.log ] || rm -f fb/res/$v.$im.$name.log
  done; done
}
run fresh X=1
run onboard FB_ONBOARD=1
run boardtype5 FB_BOARD_TYPE=5
run nophy FB_NO_MORSE_PHY=1
run nophy-onboard FB_NO_MORSE_PHY=1 FB_ONBOARD=1
for cc in US EU GB AU JP DE KR; do run region-$cc STUB_PVS_mm_region=$cc STUB_PVS_default_wifi_key=factorykey1; done
run region-EU-onboard STUB_PVS_mm_region=EU STUB_PVS_default_wifi_key=factorykey1 FB_ONBOARD=1
echo done
