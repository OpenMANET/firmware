#!/bin/sh
# usage: cmp.sh <case>  -> order-insensitive diff of every generated file (1.9 "<", 1.10 ">"), blank lines and comments dropped
. "$(dirname "$0")/../env.sh"; O=${OUTB:-$W/h/out}/$1
for f in $(cd $O && ls 19 110 2>/dev/null | grep -E '\.(conf|psk|vlan|maclist)$' | sort -u); do
  a=$O/19/$f; b=$O/110/$f
  case "$f" in wpa_supplicant-*) [ -f $b ] || b=$O/110/wpa-supplicant-${f#wpa_supplicant-};; wpa-supplicant-*) continue;; esac
  [ -f $a ] || { echo "## $f: only in 1.10"; continue; }; [ -f $b ] || { echo "## $f: only in 1.9"; continue; }
  d=$(diff <(grep -v '^\s*$' $a | grep -v '^#' | sort) <(grep -v '^\s*$' $b | grep -v '^#' | sort) | grep '^[<>]')
  [ -n "$d" ] && { echo "## $f"; echo "$d"; } || echo "## $f: same settings"
done
echo "## handler rc: 1.9 $(tail -1 $O/19/handler.out)  1.10 $(tail -1 $O/110/handler.out)"
