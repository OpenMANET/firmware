#!/bin/bash
# second round: retry count control (sandbox at 4a), then the final version 4
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
D=$S/a32/lead/wd32; B=$S/a32/lead/br32; X=$D/sbx110; X19=$S/a32/morse-user/sbx/19
t=$X/root/lib/netifd/wireless-device.uc
unrw() { sed -e "s#$X/root##g" -e "s#$X#<SBX>#g" "$t"; }
quiet() { for i in $(seq 110); do pgrep -u "$(id -u)" -x sleep > /dev/null || return 0; /usr/bin/python3 -I -c 'import time; time.sleep(1)'; done; echo "leftover sleeps remain"; }
pair() { # label110 scenario [also19]
	quiet
	"$B/timed-run.sh" 110 "$X" "$B/sc-slow/$2" "$B/res/$1.$2" "$B/host/sbin/netifd" &
	p1=$!
	[ -n "$3" ] && { "$B/timed-run.sh" 19 "$X19" "$B/sc-slow/$2" "$B/res/19.$2" & p2=$!; }
	wait $p1; [ -n "$3" ] && wait $p2
	echo "done $1 $2 $(date -u +%H:%M:%S)"
}
unrw | cmp - "$B/wireless-device.uc.lanes4a" && echo "sandbox at 4a (hook only) for the control" || exit 1
pair v4a tretry-own 19
patch "$t" < "$B/wd-lanes-4a-to-4.diff" > /dev/null || exit 1
unrw | cmp - "$B/wireless-device.uc.lanes4" && echo "sandbox copy == final version 4" || exit 1
for s in tretry-own tifdown-own tifup-own tifdown-other tifdown-oneoftwo tifdown-up tcancel-own tchange-own tnochange-own; do pair v4f $s; done
quiet; echo "all done $(date -u +%H:%M:%S)"
