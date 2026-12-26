#!/bin/bash
# usage: t7.sh <build out dir> <firmware export dir>   e.g. t7.sh $S/build31/out $S/a32/src/fw110
# Prints, per board: tree HEAD and step results, sizes of the "must be empty" files,
# files changed by setup, feed commits, buildinfo lines, and image hash checks.
out=$1; fw=$2
for b in ekh-bcm2710 ekh-bcm2711 raven venice halowlink2 ht-hd01-v2; do
  d=$out/$b
  echo "=== $b"
  grep -E "start, tree HEAD|rc=" "$d/steps.log" | sed 's/^[^ ]* //' | tr '\n' ';'; echo
  for f in tree-before.txt patch-leftovers-before.txt patch-leftovers-after-setup.txt patch-warnings.txt; do printf '%s=%sB ' "$f" "$(stat -c %s "$d/$f")"; done; echo
  echo "tree-after-setup: $(tr '\n' ';' < "$d/tree-after-setup.txt")"
  echo "feeds: $(grep -E '^[a-z]+ [0-9a-f]{40}$' "$d/feed-state.txt" | awk '{print $1"="substr($2,1,10)}' | tr '\n' ' ')"
  echo "feed files changed: $(grep -cE '^[a-z]+: ' "$d/feed-state.txt")"
  echo "setup.log: applied=$(grep -c 'Patch applied successfully' "$d/setup.log") failed=$(grep -c 'Patch failed' "$d/setup.log") offset/fuzz/Reversed/FAILED=$(grep -cE 'offset|fuzz|FAILED|Reversed' "$d/setup.log") taken-out=$(grep -c 'Taking out previously applied patch' "$d/setup.log") series=$(ls "$fw"/patches/$b/*.patch 2>/dev/null | wc -l)"
  t=$(ls -d "$d"/bin/targets/*/)
  echo "version.buildinfo: $(cat "$t/version.buildinfo")"
  miss=0; while IFS= read -r l; do grep -qxF -- "$l" "$d/config" || miss=$((miss+1)); done < "$t/config.buildinfo"
  echo "config.buildinfo lines missing from config: $miss of $(wc -l < "$t/config.buildinfo")"
  (cd "$t" && for f in *sysupgrade.img.gz *sysupgrade.bin; do [ -e "$f" ] || continue; h=$(sha256sum "$f" | cut -d' ' -f1); grep -q "^$h \*$f\$" sha256sums && echo "sha256 ok: $f" || echo "sha256 MISMATCH: $f"; done)
done
