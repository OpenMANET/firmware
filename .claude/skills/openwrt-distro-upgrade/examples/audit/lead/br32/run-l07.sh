#!/bin/bash
# L-07 tests: v3 control, then version 4, each beside 1.9's netifd. Results in $B/res/{v3c,v4,19}.<scenario>
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
D=$S/a32/lead/wd32; B=$S/a32/lead/br32; X=$D/sbx110; X19=$S/a32/morse-user/sbx/19
t=$X/root/lib/netifd/wireless-device.uc
quiet() { for i in $(seq 90); do pgrep -u "$(id -u)" -x sleep > /dev/null || return 0; /usr/bin/sleep 1; done; echo "leftover sleeps remain"; }
pair() { # label110 scenario [also19]
	quiet
	"$B/timed-run.sh" 110 "$X" "$B/sc-slow/$2" "$B/res/$1.$2" "$B/host/sbin/netifd" &
	p1=$!
	[ -n "$3" ] && { "$B/timed-run.sh" 19 "$X19" "$B/sc-slow/$2" "$B/res/19.$2" & p2=$!; }
	wait $p1; [ -n "$3" ] && wait $p2
	echo "done $1 $2 $(date -u +%H:%M:%S)"
}
patch -R "$t" < "$B/wd-lanes-3to4.diff" > /dev/null && echo "sandbox at v3 for the control"
pair v3c tifdown-own 19
patch "$t" < "$B/wd-lanes-3to4.diff" > /dev/null && echo "sandbox at v4"
sed -e "s#$X/root##g" -e "s#$X#<SBX>#g" "$t" | cmp - "$B/wireless-device.uc.lanes4" && echo "sandbox copy == lanes4"
pair v4 tifdown-own
for s in tifup-own tifdown-other tifdown-oneoftwo tifdown-up; do pair v4 $s 19; done
for s in tcancel-own tchange-own tnochange-own; do pair v4 $s; done
quiet; echo "all done $(date -u +%H:%M:%S)"
