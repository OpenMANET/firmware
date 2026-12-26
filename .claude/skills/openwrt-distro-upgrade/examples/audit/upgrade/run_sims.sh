#!/bin/bash
# usage: run_sims.sh
# Reproduces all first-boot simulations (see sim.sh for what is and is not simulated):
#   1. fresh install, 1.9 and 1.10, every row of t6/hw.tsv        -> sim/19f-<img>-<var>, sim/110f-<img>-<var>, sim/fresh_diff.txt
#   2. kept-config sets A and B1 from the 1.9 fresh result (mkkept.sh)
#   3. upgrade 1.9 -> 1.10 and 1.9 -> 1.9 with each kept set       -> sim/110u-*, sim/19u-*, sim/upgrade_summary.txt
#   4. upgraded default device vs fresh 1.10                       -> sim/upgraded_vs_fresh110.txt
#   5. regdb cases and changed-path case on rpi4-mm6108-spi        -> sim/regdb_cases.txt, sim/110u-rpi4-mm6108-spi-def-C
#   6. second 1.10 -> 1.10 run (idempotency)                       -> sim/110uu-*, sim/idempotent.txt
#   7. kept config vs final config (keptdiff.sh)                    -> sim/kept_vs_final.txt
# Sandboxes (sb/sim-*) are removed at the end except two examples.
. "$(dirname "$0")/env.sh"
mkdir -p $W/sim $W/kept; cd $W/sim
: > fresh_diff.txt; : > upgrade_summary.txt
while IFS='|' read -r img var bn model devs; do n=$img-$var
	$W/sim.sh 19 $img $var fresh 19f-$n >/dev/null 2>&1; $W/sim.sh 110-build31 $img $var fresh 110f-$n >/dev/null 2>&1
	{ echo "=== $n: rc!=0 1.9:[$(grep '### rc=[1-9]' 19f-$n/defaults.out | tr '\n' ' ')] 1.10:[$(grep '### rc=[1-9]' 110f-$n/defaults.out | tr '\n' ' ')]"
	  for f in $(ls 19f-$n/config 110f-$n/config | sort -u | grep -v ':$'); do
		[ -f 19f-$n/config/$f ] || { echo "  $f: only in 1.10"; continue; }; [ -f 110f-$n/config/$f ] || { echo "  $f: only in 1.9"; continue; }
		diff <($UCI -c 19f-$n/config -t /nonexistent show $f 2>/dev/null | sort) <($UCI -c 110f-$n/config -t /nonexistent show $f 2>/dev/null | sort) | grep '^[<>]' | grep -v 'default_wifi_key\|\.key=' | sed 's/^/  /'
	  done; } >> fresh_diff.txt
	for s in A B1; do
		$W/mkkept.sh $n $s > /dev/null
		$W/sim.sh 110-build31 $img $var upgrade 110u-$n-$s $W/kept/$n-$s $W/sb/sim-19f-$n > /dev/null 2>&1
		$W/sim.sh 19 $img $var upgrade 19u-$n-$s $W/kept/$n-$s $W/sb/sim-19f-$n > /dev/null 2>&1
		{ echo "######## $n kept set $s: 1.9 -> 1.10 (marker: $(grep -c openmanet-restored-wireless 110u-$n-$s/tmp.ls); rc!=0: $(grep '### rc=[1-9]' 110u-$n-$s/defaults.out | tr '\n' ' '))"; $W/simdiff.sh 110u-$n-$s
		  echo "######## $n kept set $s: 1.9 -> 1.9 (marker: $(grep -c openmanet-restored-wireless 19u-$n-$s/tmp.ls); rc!=0: $(grep '### rc=[1-9]' 19u-$n-$s/defaults.out | tr '\n' ' '))"; $W/simdiff.sh 19u-$n-$s; } >> upgrade_summary.txt
	done
done < $W/t6/hw.tsv
for d in 110f-*-*; do n=${d#110f-}; [ -d 110u-$n-A ] || continue
	for f in $(ls 110u-$n-A/config $d/config | sort -u | grep -v ':$'); do
		[ -f $d/config/$f ] || { echo "$n|$f|file only on upgraded device"; continue; }
		[ -f 110u-$n-A/config/$f ] || { echo "$n|$f|file only on fresh 1.10"; continue; }
		diff <($UCI -c 110u-$n-A/config -t /nonexistent show $f 2>/dev/null | sort) <($UCI -c $d/config -t /nonexistent show $f 2>/dev/null | sort) | grep '^[<>]' | grep -v 'default_wifi_key\|\.key=\|dhcp_default_duid\|ula_prefix' | sed 's/^</upgraded:/; s/^>/fresh:/' | while read l; do echo "$n|$f|$l"; done
	done; done > upgraded_vs_fresh110.txt
n=rpi4-mm6108-spi-def
for cc_ch in "DE 2" "GB 6" "FR 2" "KR 5" "SG 38" "AU 44" "US 42" "JP 13" "FL 1"; do set -- $cc_ch; rm -rf "${W:?}/kept/$n-R"; cp -a $W/kept/$n-A $W/kept/$n-R; mkdir -p $W/kept/$n-R.uci
	$UCI -c $W/kept/$n-R -t $W/kept/$n-R.uci set wireless.radio1.country=$1; $UCI -c $W/kept/$n-R -t $W/kept/$n-R.uci set wireless.radio1.channel=$2; $UCI -c $W/kept/$n-R -t $W/kept/$n-R.uci commit; rm -rf "${W:?}/kept/$n-R.uci"
	$W/sim.sh 110-build31 rpi4-mm6108-spi def upgrade 110u-$n-R $W/kept/$n-R $W/sb/sim-19f-$n >/dev/null 2>&1
	echo "kept country=$1 channel=$2 -> after 1.10 first boot: $($UCI -c 110u-$n-R/config -t /nonexistent show wireless.radio1 | grep 'channel=\|country=\|chanbw\|op_class' | sed 's/wireless.radio1.//' | tr '\n' ' ')"
	$W/sim.sh 19 rpi4-mm6108-spi def upgrade 19u-$n-R $W/kept/$n-R $W/sb/sim-19f-$n >/dev/null 2>&1
	echo "     same kept config, 1.9 -> 1.9: $($UCI -c 19u-$n-R/config -t /nonexistent show wireless.radio1 | grep 'channel=\|country=\|chanbw\|op_class' | sed 's/wireless.radio1.//' | tr '\n' ' ')"
done > regdb_cases.txt 2>&1
rm -rf "${W:?}/kept/$n-C"; cp -a $W/kept/$n-B1 $W/kept/$n-C; mkdir -p $W/kept/$n-C.uci
$UCI -c $W/kept/$n-C -t $W/kept/$n-C.uci set wireless.radio1.path='platform/soc/OLDNAME.spi/spi_master/spi7/spi7.0'; $UCI -c $W/kept/$n-C -t $W/kept/$n-C.uci set wireless.radio0.path='platform/soc/OLDNAME.mmc/mmc_host/mmc9/mmc9:0001/mmc9:0001:1'; $UCI -c $W/kept/$n-C -t $W/kept/$n-C.uci commit; rm -rf "${W:?}/kept/$n-C.uci"
$W/sim.sh 110-build31 rpi4-mm6108-spi def upgrade 110u-$n-C $W/kept/$n-C $W/sb/sim-19f-$n >/dev/null 2>&1
: > idempotent.txt
for n in rpi4-mm6108-spi-def halowlink2-mm8108-def venice-mm8108-usb-gw73xx; do img=${n%-*}; var=${n##*-}
	$W/sim.sh 110-build31 $img $var upgrade 110uu-$n-B1 $W/sb/sim-110u-$n-B1/etc/config $W/sb/sim-110u-$n-B1 > /dev/null 2>&1
	echo "second run 1.10 -> 1.10 on the result of 1.9 -> 1.10 (kept set B1), $n: changes: [$($W/simdiff.sh 110uu-$n-B1 | tr '\n' ' ')]" >> idempotent.txt
done
# kept config -> final config (includes what config_generate / board.d / "wifi config" changed before the uci-defaults)
: > kept_vs_final.txt
while IFS='|' read -r img var bn model devs; do n=$img-$var; for s in A B1; do
	{ echo "######## $n kept set $s: kept -> final after 1.9 -> 1.10"; $W/keptdiff.sh $n $s 110u-$n-$s; echo "######## $n kept set $s: kept -> final after 1.9 -> 1.9"; $W/keptdiff.sh $n $s 19u-$n-$s; } >> kept_vs_final.txt
done; done < $W/t6/hw.tsv
for d in "$W"/sb/sim-*; do case "$d" in */sim-19f-rpi4-mm6108-spi-def|*/sim-110u-rpi4-mm6108-spi-def-B1) ;; *) rm -rf "${d:?}";; esac; done
rm -rf "${W:?}"/kept/*.uci
echo "run_sims done: $(date -u +%H:%M:%S)"
