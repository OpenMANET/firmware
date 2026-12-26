#!/bin/bash
# usage: simdiff.sh <sim result name>   -> what the uci-defaults run changed in /etc/config (before -> after)
. "$(dirname "$0")/env.sh"
d=$W/sim/$1
for f in $(ls $d/config $d/config_before | sort -u | grep -v ":$"); do
  [ -f $d/config_before/$f ] || { echo "+ new file $f"; continue; }; [ -f $d/config/$f ] || { echo "- removed file $f"; continue; }
  # compare as uci show output so that pure re-formatting by uci commit does not count
  x=$(diff <($UCI -c $d/config_before -t /nonexistent show $f 2>/dev/null | sort) <($UCI -c $d/config -t /nonexistent show $f 2>/dev/null | sort) | grep '^[<>]')
  [ -n "$x" ] && { echo "~ $f"; echo "$x" | sed 's/^/    /'; }
done
