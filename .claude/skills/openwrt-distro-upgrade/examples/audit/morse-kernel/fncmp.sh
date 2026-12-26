#!/bin/sh
# usage: fncmp.sh <relative file> <function>...   ; compares function bodies between $D19 and $D110
f=$1; shift
for fn in "$@"; do
  a=$W/logs/fn/19-$(basename $f .c)-$fn.c; b=$W/logs/fn/110-$(basename $f .c)-$fn.c
  python3 -I $W/fn.py $D19/$f $fn 2>/dev/null | sed -E 's/^ *[0-9]+  //' | tail -n +2 > $a
  python3 -I $W/fn.py $D110/$f $fn 2>/dev/null | sed -E 's/^ *[0-9]+  //' | tail -n +2 > $b
  echo "$f $fn: $(wc -l < $a)/$(wc -l < $b) lines; -$(diff $a $b | grep -c '^<') +$(diff $a $b | grep -c '^>')"
done
