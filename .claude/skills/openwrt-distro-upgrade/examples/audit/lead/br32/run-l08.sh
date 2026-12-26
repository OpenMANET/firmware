#!/bin/bash
# usage: run-l08.sh <label> <19|110> <sandbox dir> <netifd binary or -> <scenario>...
# Runs the scenarios one after the other in one sandbox. Before each, ends what an earlier scenario left
# behind in THIS sandbox (stub scripts and their sleeps, found by SBXLOG in their environment).
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
B=$S/a32/lead/br32
L=$1; V=$2; X=$3; NB=$4; shift 4; [ "$NB" = - ] && NB=
left() { for p in $(pgrep -u "$(id -u)"); do [ -r /proc/$p/environ ] && tr '\0' '\n' < /proc/$p/environ 2>/dev/null | grep -qx "SBXLOG=$X/log" && echo $p; done; }
clean() { local i; for i in 1 2 3 4 5; do ps=$(left); [ -z "$ps" ] && return 0; kill $ps 2>/dev/null; /usr/bin/python3 -I -c 'import time; time.sleep(1)'; done; echo "leftovers remain in $X: $(left | tr '\n' ' ')"; }
for s in "$@"; do
	clean
	"$B/timed-run.sh" "$V" "$X" "$B/sc-slow/$s" "$B/res/$L.$s" $NB
	echo "done $L $s $(date -u +%H:%M:%S)"
done
clean; echo "all done $L $(date -u +%H:%M:%S)"
