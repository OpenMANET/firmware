#!/bin/bash
# usage: mk-l3.sh <review32> <sandbox name> <side 19|110> [<wireless-device.uc>] [nodummy]
# lanes/mk-l.sh + a second, env-driven hook in the service stub: STUB_SVC_RESTART_DELAY delays
# "service smart_manager restart" (the Morse handler calls it after wireless_set_up). Inert without the variable.
set -e
W=$1; N=$2; V=$3; WD=$4; ND=$5
bash $W/lanes/mk-l.sh $W $N $V $WD
sed -i 's#^log "service \$\*"; #log "service $*"; if [ "$1 $2" = "smart_manager restart" ] \&\& [ -n "$STUB_SVC_RESTART_DELAY" ]; then /usr/bin/sleep $STUB_SVC_RESTART_DELAY; fi; #' $W/sbx/$N/stubbin/service
grep -q STUB_SVC_RESTART_DELAY $W/sbx/$N/stubbin/service
[ "$ND" = nodummy ] && rm -f $W/sbx/$N/root/lib/netifd/wireless/dummy.sh
echo "sandbox $N: restart-delay hook added${ND:+, dummy handler removed}"
