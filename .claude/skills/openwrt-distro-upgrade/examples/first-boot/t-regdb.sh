#!/bin/bash
# Test cases for 99-migrate-eu-channels (widened regdb migration).
S=/tmp/claude-1000/-home-corey-firmware--claude-worktrees-bridge-cse-01R2usXmLLLaVCAvC161JcXd/c08b5f3c-c6ad-567c-a074-164564b5d768/scratchpad
PKG=${PKG:-$S/pkgs-1.10/morse-micro/netifd-morse}
ROOT=$S/regmig/root
SCRIPT=99-migrate-eu-channels
pass=0; fail=0

run() { # run the script the way uci_apply_defaults does; prints rc
	(cd "$ROOT/etc/uci-defaults" && PATH="$ROOT/bin:$PATH" busybox ash -c 'L="$2"; logger() { echo "logger: $*" >> "$L"; }; ( . "./$1" ); echo $?' sh "$SCRIPT" "$ROOT/tmp/logger.log")
}
setup() { # setup <sysupgrade 0|1> ; wireless config from stdin
	bash $S/regmig/mkroot.sh "$ROOT" "$PKG"
	cat > "$ROOT/etc/config/wireless"
	[ "$1" = 1 ] && : > "$ROOT/sysupgrade.tgz"
	return 0
}
get() { "$ROOT/bin/uci" -q get "$1"; }
expect() { # expect <desc> <uci path> <value or ABSENT>
	local v; v="$(get "$2")" || v=ABSENT
	if [ "$v" = "$3" ]; then pass=$((pass+1)); echo "  ok   $1: $2=$v"
	else fail=$((fail+1)); echo "  FAIL $1: $2=$v (want $3)"; fi
}
expect_rc() { if [ "$2" = 0 ]; then pass=$((pass+1)); echo "  ok   $1: rc=0"; else fail=$((fail+1)); echo "  FAIL $1: rc=$2"; fi; }

dev() { # dev <name> <type> [option value]...
	local n=$1 t=$2; shift 2
	echo "config wifi-device '$n'"; echo "	option type '$t'"
	while [ $# -gt 1 ]; do echo "	option $1 '$2'"; shift 2; done
	echo
}

echo "T1 fresh install: no sysupgrade.tgz"
dev radio0 morse country EU channel 2 s1g_chanbw 2 | setup 0
rc=$(run); expect_rc T1 "$rc"
expect T1 wireless.radio0.channel 2
expect T1 system.@system[0].morse_regdb_migrated 2.15.0

echo "T2 marker already set: no change"
dev radio0 morse country EU channel 2 | setup 1
"$ROOT/bin/uci" set system.@system[0].morse_regdb_migrated=2.15.0; "$ROOT/bin/uci" commit system
rc=$(run); expect_rc T2 "$rc"; expect T2 wireless.radio0.channel 2

echo "T3 EU ch2 2MHz op_class 67"
dev radio0 morse country EU channel 2 s1g_chanbw 2 op_class 67 s1g_prim_chwidth 0 | setup 1
rc=$(run); expect_rc T3 "$rc"
expect T3 wireless.radio0.channel 5; expect T3 wireless.radio0.s1g_chanbw ABSENT
expect T3 wireless.radio0.op_class ABSENT; expect T3 wireless.radio0.s1g_prim_chwidth ABSENT
expect T3 system.@system[0].morse_regdb_migrated 2.15.0

echo "T4 EU auto with s1g_chanbw 2 stays auto"
dev radio0 morse country EU channel auto s1g_chanbw 2 | setup 1
rc=$(run); expect_rc T4 "$rc"; expect T4 wireless.radio0.channel auto; expect T4 wireless.radio0.s1g_chanbw ABSENT

echo "T5 GB ch6; DE ch1 kept; DE ch1 stale op_class 67 dropped only"
{ dev radio0 morse country GB channel 6; dev radio1 morse country DE channel 1; dev radio2 morse country DE channel 1 op_class 7; } | setup 1
rc=$(run); expect_rc T5 "$rc"
expect T5 wireless.radio0.channel 7; expect T5 wireless.radio1.channel 1
expect T5 wireless.radio2.channel 1; expect T5 wireless.radio2.op_class ABSENT

echo "T6 FL ch3 -> LI ch3; FL ch2 -> LI default"
{ dev radio0 morse country FL channel 3; dev radio1 morse country FL channel 2 s1g_chanbw 2; } | setup 1
rc=$(run); expect_rc T6 "$rc"
expect T6 wireless.radio0.country LI; expect T6 wireless.radio0.channel 3
expect T6 wireless.radio1.country LI; expect T6 wireless.radio1.channel 5; expect T6 wireless.radio1.s1g_chanbw ABSENT

echo "T7 KR ch1 (renumbered) -> default; KR auto kept"
{ dev radio0 morse country KR channel 1 s1g_chanbw 1 op_class 14; dev radio1 morse country KR channel auto; } | setup 1
rc=$(run); expect_rc T7 "$rc"
expect T7 wireless.radio0.channel 5; expect T7 wireless.radio0.op_class ABSENT; expect T7 wireless.radio1.channel auto

echo "T8 AR ch27 bw1 -> AR default 1 MHz; CO ch44 (no width) -> default widest"
{ dev radio0 morse country AR channel 27 s1g_chanbw 1; dev radio1 morse country CO channel 44; } | setup 1
rc=$(run); expect_rc T8 "$rc"
expect T8 wireless.radio0.channel 38; expect T8 wireless.radio0.s1g_chanbw ABSENT
expect T8 wireless.radio1.channel 55

echo "T9 SG ch38 -> default (now 8 MHz ch38); SG ch37 kept; SG ch37 with its op_class 68 kept"
{ dev radio0 morse country SG channel 38; dev radio1 morse country SG channel 37; dev radio2 morse country SG channel 37 op_class 68; } | setup 1
rc=$(run); expect_rc T9 "$rc"
expect T9 wireless.radio0.channel 38; expect T9 wireless.radio1.channel 37
expect T9 wireless.radio2.channel 37; expect T9 wireless.radio2.op_class 68

echo "T10 untouched: US ch42, AU with chzn, non-morse EU device"
{ dev radio0 morse country US channel 42 op_class 69; dev radio1 morse country AU channel 27 s1g_chzn 80211_2020; dev radio2 mac80211 country EU channel 2; } | setup 1
rc=$(run); expect_rc T10 "$rc"
expect T10 wireless.radio0.channel 42; expect T10 wireless.radio0.op_class 69
expect T10 wireless.radio1.channel 27; expect T10 wireless.radio2.channel 2

echo "T11 auto first, then a lost numeric channel (auto_channel global)"
{ dev radio0 morse country EU channel auto; dev radio1 morse country GB channel 2; } | setup 1
rc=$(run); expect_rc T11 "$rc"; expect T11 wireless.radio0.channel auto; expect T11 wireless.radio1.channel 7

echo "T12 second run after migration: nothing changes"
rc=$(run); expect_rc T12 "$rc"; expect T12 wireless.radio1.channel 7

echo "T13 last section is a non-morse device: rc 0"
{ dev radio0 morse country EU channel 1; dev radio1 mac80211 channel 6; } | setup 1
rc=$(run); expect_rc T13 "$rc"

echo "T14 1.10 to 1.10.x: AR ch40 chosen on 1.10 is kept (marker set)"
dev radio0 morse country AR channel 40 | setup 1
"$ROOT/bin/uci" set system.@system[0].morse_regdb_migrated=2.15.0; "$ROOT/bin/uci" commit system
rc=$(run); expect_rc T14 "$rc"; expect T14 wireless.radio0.channel 40

echo "T15 control: the same config without the marker would be moved"
dev radio0 morse country AR channel 40 | setup 1
rc=$(run); expect_rc T15 "$rc"; expect T15 wireless.radio0.channel 55
echo "--- logger output of the last run:"; cat "$ROOT/tmp/logger.log"

echo "RESULT pass=$pass fail=$fail"
