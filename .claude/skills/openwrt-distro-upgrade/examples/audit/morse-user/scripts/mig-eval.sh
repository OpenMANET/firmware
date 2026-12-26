#!/bin/bash
# mig-eval.sh <side 19|110> <wireless file> <out>
# For every wifi-device of type morse in the file: run the HANDLER's _get_regulatory (morse_utils.sh of that side, with that side's regdb)
# output: section country channel bw op -> rc resolved-channel resolved-bw resolved-op centre-freq
. "$(dirname "$0")/../env.sh"
V=$1; WF=$2; OUT=$3
SBX=$W/fb/sbx/$V.rpi4-mm6108-sdio; R=$SBX/root
[ -d $R ] || SBX_DIR=$SBX $W/scripts/mk-sandbox.sh $V rpi4-mm6108-sdio > /dev/null
T=$W/mig/tmp.$V; rm -rf "${T:?}"; mkdir -p $T/cfg $T/tmp; cp $WF $T/cfg/wireless
env -i PATH=$SBX/bbbin:/usr/bin HP=$W/hb/host$V T=$T R=$R $SBX/bbbin/ash -c '
uci() { $HP/bin/uci -c $T/cfg -t $T/tmp "$@"; }
. $R/lib/netifd/morse/morse_utils.sh
for s in $(uci show wireless | sed -n "s/^wireless\.\([a-z0-9_]*\)=wifi-device$/\1/p"); do
  cc=$(uci -q get wireless.$s.country); ch=$(uci -q get wireless.$s.channel); bw=$(uci -q get wireless.$s.s1g_chanbw); op=$(uci -q get wireless.$s.op_class); cz=$(uci -q get wireless.$s.s1g_chzn)
  ( unset auto_channel center_freq; _get_regulatory "$cc" "$ch" "$bw" "$op" "$cz"; rc=$?; echo "$s $cc ${ch:--} ${bw:--} ${op:--} -> $rc ${channel:--} ${s1g_chanbw:--} ${op_class:--} ${center_freq:--}" )
done' > $OUT 2> $OUT.err
[ -s $OUT.err ] || rm -f $OUT.err
