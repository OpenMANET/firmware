#!/bin/sh
# usage: runcase.sh <case-name> <phy-profile> [driver]   (case file: cases/<case-name>.uci)
. "$(dirname "$0")/../env.sh"; H=$W/h
c=$1; prof=$2; drv=${3:-mac80211}
CASES=${CASES:-$H/cases}; OUTB=${OUTB:-$H/out}; OUT=$OUTB/$c; rm -rf "${OUT:?}"; mkdir -p $OUT/19 $OUT/110
export H PHY_IW=$H/phy/$prof/iw.txt PHY_NL=$H/phy/$prof/nl.json REAL_UCODE=$UCODE REG_COUNTRY=${REG_COUNTRY:-US}
python3 -I $H/mkcfg.py $CASES/$c.uci $W/dump19-$drv.json radio0 $OUT || exit 1
F19="eap 11ac 11ax 11be 11r acs sae owe suiteb192 hs20 wps fils ocv mesh"
# hostapd_s1g feature probes: only -vfils is used by the Morse scripts; CONFIG_FILS is not in the hostapd_s1g Makefile of either version
FEATURES_S1G="sae owe 11r hs20 wps acs 11ac dpp dpp2 dpp3"; export FEATURES_S1G
# ---- 1.9 ----
SB=$W/sb19; export SB CASE_OUT=$OUT/19 FEATURES="$F19"
rm -rf "${SB:?}/root/var/run" "${SB:?}/root/tmp"; mkdir -p $SB/root/var/run $SB/root/tmp
[ -f $SB/root/etc/modules.d/mm8108.orig ] && cp $SB/root/etc/modules.d/mm8108.orig $SB/root/etc/modules.d/mm8108
if [ "$(cat $OUT/disabled19.txt)" = 1 ]; then echo "device disabled: no setup" > $OUT/19/handler.out
else ( cd $SB/root/lib/netifd/wireless && env -i PATH=$H/stubs:/usr/bin:/bin H=$H SB=$SB CASE_OUT=$CASE_OUT PHY_IW=$PHY_IW FEATURES="$FEATURES" FEATURES_S1G="$FEATURES_S1G" REG_COUNTRY=$REG_COUNTRY \
     TMPDIR=$SB/root/tmp busybox ash $H/runsh.sh ./$drv.sh $drv setup radio0 "$(cat $OUT/json19.txt)" > $CASE_OUT/handler.out 2>&1; echo "rc=$?" >> $CASE_OUT/handler.out ); fi
for f in $SB/root/var/run/*.conf $SB/root/var/run/*.psk $SB/root/var/run/*.vlan $SB/root/var/run/*.maclist; do [ -f "$f" ] && sed "s#$SB/root##g" "$f" > $OUT/19/$(basename $f); done
# ---- 1.10 ----
SB=$W/sb110; export SB CASE_OUT=$OUT/110 FEATURES="$F19 dpp2"
rm -rf "${SB:?}/root/var/run" "${SB:?}/root/tmp"; mkdir -p $SB/root/var/run $SB/root/tmp
[ -f $SB/root/etc/modules.d/mm8108.orig ] && cp $SB/root/etc/modules.d/mm8108.orig $SB/root/etc/modules.d/mm8108
cp $OUT/uci.json $CASE_OUT/uci.json
( cd $SB/root/lib/netifd && env -i PATH=$H/stubs:/usr/bin:/bin H=$H SB=$SB CASE_OUT=$CASE_OUT PHY_IW=$PHY_IW PHY_NL=$PHY_NL FEATURES="$FEATURES" FEATURES_S1G="$FEATURES_S1G" REAL_UCODE=$REAL_UCODE REG_COUNTRY=$REG_COUNTRY \
    $UCODE -L "$H/uc/*.uc" -L "$SB/root/usr/share/ucode/*.uc" $H/drive110.uc > $CASE_OUT/netifd.out 2>&1 )
# a shell handler (morse.sh) is run under busybox ash with the function layer; the ucode handler is run directly
if head -1 $SB/root/lib/netifd/wireless/$drv.sh | grep -q ucode; then RUN110=; else RUN110="busybox ash $H/runsh.sh"; fi
if [ -f $CASE_OUT/json110-radio0-setup.txt ]; then
  ( cd $SB/root/lib/netifd/wireless && env -i PATH=$H/stubs:/usr/bin:/bin H=$H SB=$SB CASE_OUT=$CASE_OUT PHY_IW=$PHY_IW PHY_NL=$PHY_NL FEATURES="$FEATURES" FEATURES_S1G="$FEATURES_S1G" REAL_UCODE=$REAL_UCODE REG_COUNTRY=$REG_COUNTRY \
    TMPDIR=$SB/root/tmp $RUN110 ./$drv.sh $drv setup radio0 "$(cat $CASE_OUT/json110-radio0-setup.txt)" > $CASE_OUT/handler.out 2>&1; echo "rc=$?" >> $CASE_OUT/handler.out )
else echo "netifd started no setup handler for radio0" > $CASE_OUT/handler.out; fi
for f in $SB/root/var/run/*.conf $SB/root/var/run/*.psk $SB/root/var/run/*.vlan $SB/root/var/run/*.maclist; do [ -f "$f" ] && sed "s#$SB/root##g" "$f" > $OUT/110/$(basename $f); done
for v in 19 110; do [ -f $OUT/$v/calls.log ] && sed -i "s#$W/sb$v/root##g" $OUT/$v/calls.log; sed -i "s#$W/sb$v/root##g" $OUT/$v/handler.out; done
if [ "$drv" = morse ]; then for v in 19 110; do cp $W/sb$v/root/etc/modules.d/mm8108 $OUT/$v/modules.d-mm8108.conf
  grep -v 'service get_data\|mld_set' $OUT/$v/calls.log 2>/dev/null | sed 's/"interface": "[0-9]*"/"interface": "N"/' > $OUT/$v/calls.conf; done; fi
exit 0
