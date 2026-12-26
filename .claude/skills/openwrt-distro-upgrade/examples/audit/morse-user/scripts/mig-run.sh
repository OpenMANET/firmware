#!/bin/bash
# mig-run.sh <wireless-in> <wireless-out> <log-out> : run the 1.10 /usr/libexec/morse-regdb-migrate on a wireless config (sandbox, stubs)
. "$(dirname "$0")/../env.sh"
IN=$1; OUT=$2; LOG=$3
SBX=$W/fb/sbx/110.rpi4-mm6108-sdio; R=$SBX/root
[ -d $R ] || SBX_DIR=$SBX $W/scripts/mk-sandbox.sh 110 rpi4-mm6108-sdio > /dev/null
rm -rf "${R:?}/etc/config" "${R:?}/tmp" $SBX/log/*; mkdir -p $R/etc/config $R/tmp/.uci $SBX/log
cp $IN $R/etc/config/wireless; printf "config system\n\toption hostname 'OpenMANET'\n" > $R/etc/config/system
env -i PATH=$SBX/stubbin:$SBX/bbbin HOME=$SBX $SBX/bbbin/ash $R/usr/libexec/morse-regdb-migrate > $LOG.out 2>&1; echo "rc=$?" >> $LOG.out
cp $R/etc/config/wireless $OUT
grep '^logger' $SBX/log/cmds.log > $LOG 2>/dev/null
env -i PATH=$SBX/stubbin:$SBX/bbbin $SBX/stubbin/uci show system | grep morse_regdb >> $LOG.out
