#!/bin/bash
# needed.sh <root> <binary...> : print NEEDED libs of each binary and whether each lib exists in the image root
root=$1; shift
for b in "$@"; do
  f=$root/$b
  if [ ! -e "$f" ]; then echo "$b: MISSING"; continue; fi
  libs=$(readelf -d "$f" 2>/dev/null | sed -n 's/.*(NEEDED).*\[\(.*\)\]/\1/p')
  out=""
  for l in $libs; do
    hit=""
    for d in lib usr/lib lib64 usr/lib64; do [ -e "$root/$d/$l" ] && hit=1; done
    if [ -n "$hit" ]; then out="$out $l"; else out="$out $l(ABSENT)"; fi
  done
  echo "$b:$out"
done
