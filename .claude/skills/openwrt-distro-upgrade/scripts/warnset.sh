#!/bin/bash
# usage: warnset.sh <old build.log> <new build.log>
# Compares the sets of unique compiler warnings ("file:line:col: warning: text")
# of two V=s build logs. Raw warning counts vary from build to build (parallel
# ordering, host tools that were or were not rebuilt), so only the unique sets
# say whether a change introduced a warning. A warning that only moved to
# another line is reported as "moved", not as new. At most WARN_MAX (40) new
# warnings are printed; the count is always complete.
set -u
old=$(mktemp); new=$(mktemp); trap 'rm -f "$old" "$new" "$old.k"' EXIT
grep -oE '[^ /]+:[0-9]+:[0-9]+: warning: .*' "$1" | sort -u > "$old"
grep -oE '[^ /]+:[0-9]+:[0-9]+: warning: .*' "$2" | sort -u > "$new"
comm -23 "$old" "$new" | sed -E 's/:[0-9]+:[0-9]+: / /' | sort > "$old.k"
moved=0; fresh=0
while IFS= read -r w; do
	k=$(echo "$w" | sed -E 's/:[0-9]+:[0-9]+: / /')
	if grep -qxF "$k" "$old.k"; then moved=$((moved+1)); else fresh=$((fresh+1)); [ $fresh -le "${WARN_MAX:-40}" ] && echo "  NEW WARNING: $w" | cut -c1-240; fi
done < <(comm -13 "$old" "$new")
[ $fresh -gt "${WARN_MAX:-40}" ] && echo "  ... $((fresh - ${WARN_MAX:-40})) more new warnings not shown (set WARN_MAX to see them)"
echo "unique compiler warnings: old $(wc -l < "$old") new $(wc -l < "$new"); removed $(comm -23 "$old" "$new" | wc -l), moved line $moved, new $fresh"
