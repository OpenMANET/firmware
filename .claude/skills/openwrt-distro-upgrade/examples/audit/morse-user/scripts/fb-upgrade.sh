#!/bin/bash
# fb-upgrade.sh : simulate "sysupgrade keeping settings" from a 1.9 config, on 1.9 (reference) and on 1.10, for all images.
. "$(dirname "$0")/../env.sh"
cd $W; mkdir -p fb/up fb/upres
for im in $IMGS; do
  base=fb/res/19.$im.fresh/wireless.final      # what 1.9 wrote on its first boot
  sed -E "s/(option key ')[A-Za-z0-9]{8}'/\1userkey01'/" $base > fb/up/$im.default
  # user-configured mesh + ap on US channel 28
  awk '/config wifi-iface/ {exit} {print}' fb/up/$im.default | sed "s/option channel '42'/option channel '28'/" > fb/up/$im.mesh
  printf "\toption txpower '20'\n\nconfig wifi-iface 'default_radio0'\n\toption device 'radio0'\n\toption mode 'mesh'\n\toption mesh_id 'openmanet'\n\toption network 'ahwlan'\n\toption encryption 'sae'\n\toption key 'meshkey123'\n\nconfig wifi-iface 'wifinet1'\n\toption device 'radio0'\n\toption mode 'ap'\n\toption ssid 'field-ap'\n\toption network 'lan'\n\toption encryption 'sae'\n\toption key 'apkey12345'\n" >> fb/up/$im.mesh
  sed "s/option country 'US'/option country 'DE'/; s/option channel '28'/option channel '2'/" fb/up/$im.mesh > fb/up/$im.de2
  sed "s/option country 'US'/option country 'KR'/; s/option channel '28'/option channel '8'/" fb/up/$im.mesh > fb/up/$im.kr8
  sed "s/option country 'US'/option country 'EU'/; s/option channel '28'/option channel 'auto'\n\toption s1g_chanbw '2'/" fb/up/$im.mesh > fb/up/$im.euauto2
  sed "s/option channel '42'/option channel '42'\n\toption s1g_chanbw '2'/" fb/up/$im.default > fb/up/$im.us42bw2
  sed "s/option reconf '0'/option reconf '0'\n\toption disabled '1'/; /option disabled '0'/d" fb/up/$im.mesh > fb/up/$im.disabled
  for cfg in default mesh de2 kr8 euauto2 us42bw2 disabled; do for v in 19 110; do
    FB_UPGRADE=1 FB_WIRELESS=$W/fb/up/$im.$cfg scripts/fb-run.sh $v $im fb/upres/$v.$im.$cfg > fb/upres/$v.$im.$cfg.log 2>&1 || echo "RUNFAIL $v $im $cfg"
    [ -s fb/upres/$v.$im.$cfg.log ] || rm -f fb/upres/$v.$im.$cfg.log
  done; done
done
echo done
