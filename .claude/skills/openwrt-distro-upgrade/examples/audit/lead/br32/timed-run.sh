#!/bin/bash
# usage: timed-run.sh <19|110> <sandbox dir> <scenario dir> <result dir> [netifd binary]
# Runs one scenario with run-sc.sh and writes <result dir>.times: each new line of the
# sandbox's cmds.log (handler starts, actions, stub calls) with the seconds since the start.
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
V=$1; X=$2; SC=$3; RES=$4; NB=$5
export SBX_DIR=$X; [ -n "$NB" ] && export NETIFD_BIN=$NB
T=$RES.times; : > "$T"; rm -f "$X/log/cmds.log"
"$S/a32/lead/wd32/run-sc.sh" "$V" "$SC" "$RES" > "$RES.log" 2>&1 &
pid=$!
t0=$(date +%s.%N); n=0
while kill -0 $pid 2>/dev/null; do
	if [ -f "$X/log/cmds.log" ]; then
		c=$(wc -l < "$X/log/cmds.log")
		[ "$c" -lt "$n" ] && n=0
		if [ "$c" -gt "$n" ]; then
			now=$(date +%s.%N)
			sed -n "$((n+1)),${c}p" "$X/log/cmds.log" | grep -E '^(HANDLER|ACTION|TIMEOUT|kmodloader|rmmod)' | while IFS= read -r l; do printf '%6.1f %s\n' "$(echo "$now - $t0" | /usr/bin/bc -l)" "$l"; done >> "$T"
			n=$c
		fi
	fi
	/usr/bin/sleep 0.1
done
wait $pid
