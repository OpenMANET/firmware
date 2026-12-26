#!/bin/bash
# usage: keptdiff.sh <image-variant> <kept set> <sim result name>
# Compares the kept 1.9 config set (kept/<image-variant>-<set>) with the final /etc/config of an upgrade simulation,
# as "uci show" output. Unlike simdiff.sh this also shows changes made by config_generate / board.d / "wifi config",
# which run before the uci-defaults scripts.
. "$(dirname "$0")/env.sh"
k=$W/kept/$1-$2; d=$W/sim/$3/config; p=$W/sb/sim-19f-$1
for f in $(ls $k $d | sort -u | grep -v ':$'); do
  [ -f $k/$f ] || { echo "+ new file $f"; continue; }; [ -f $d/$f ] || { echo "- removed file $f"; continue; }
  x=$(diff <($UCI -c $k -t /nonexistent show $f 2>/dev/null | sed "s|$p||g" | sort) <($UCI -c $d -t /nonexistent show $f 2>/dev/null | sort) | grep '^[<>]' | sed 's/\(key=\).*/\1<hidden>/')
  [ -n "$x" ] && { echo "~ $f"; echo "$x" | sed 's/^/    /'; }
done
